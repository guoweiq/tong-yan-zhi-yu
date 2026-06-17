"""
童言稚语播放器
主入口文件
版本: v1.6.0

一个专为幼儿设计的多媒体学习播放器，包含：
- 幼儿档案管理
- 儿歌馆
- 有声绘本
- 单词卡
- 主题推荐
- 学习记录
- 家长备注
- 自定义上传
- 家长专区
- 智能推荐
- 使用时长控制
- 错误日志系统
- 审计日志系统
- 数据迁移机制
- 敏感数据加密
- 加载状态提示
- CSRF防护
- 全局异常捕获
"""

import streamlit as st
import time
import traceback
from datetime import datetime, timedelta

from config import PAGE_CONFIG, VERSION, APP_NAME, DEFAULT_DURATION_LIMIT
from database.db_manager import DBManager
from utils.helpers import hash_password, format_duration
from utils.logger import log_info, log_warning, log_error, log_duration_lock
from utils.csrf import init_csrf_token
from styles import get_all_css

# 导入各功能模块
from modules.kids import show_kids_manager
from modules.songs import show_songs_library
from modules.books import show_books_library
from modules.words import show_words_library
from modules.themes import show_themes_recommendation
from modules.records import show_learning_records
from modules.notes import show_parent_notes
from modules.upload import show_upload_manager
from modules.parent import show_parent_zone
from modules.recommend import show_smart_recommendation


# ==================== 全局加载状态管理 ====================

class LoadingState:
    """
    全局加载状态管理器
    提供温馨的卡通风格加载提示
    """

    # 加载状态文案（emoji + 中文）
    MESSAGES = {
        "loading_db": "🐰 正在加载数据...",
        "loading_upload": "📦 正在上传文件...",
        "saving": "💾 正在保存...",
        "switching": "🚀 正在切换页面...",
        "processing": "✨ 正在处理...",
        "deleting": "🗑️ 正在删除...",
        "searching": "🔍 正在搜索...",
        "exporting": "📤 正在导出...",
    }

    @staticmethod
    def show(spinner_key: str = "loading_db"):
        """
        显示加载spinner

        参数:
            spinner_key: 加载类型键名
        """
        message = LoadingState.MESSAGES.get(spinner_key, "🌟 正在加载...")
        return st.spinner(message)

    @staticmethod
    def show_progress(label: str = "📦 正在上传文件..."):
        """
        显示进度条

        参数:
            label: 进度条标签

        返回:
            progress对象和空文本占位符
        """
        progress_text = st.empty()
        progress_bar = st.progress(0, text=label)
        return progress_bar, progress_text

    @staticmethod
    def update_progress(progress_bar, progress_text, current: int, total: int, item_name: str = ""):
        """
        更新进度条

        参数:
            progress_bar: 进度条对象
            progress_text: 文本占位符
            current: 当前进度
            total: 总数
            item_name: 当前处理项名称
        """
        pct = min(current / total, 1.0) if total > 0 else 0
        progress_bar.progress(pct, text=f"📦 正在处理 {current}/{total}...")
        if item_name:
            progress_text.markdown(
                f"<p style='color:#4ECDC4; font-size:16px;'>"
                f"⏳ 当前: <strong>{item_name}</strong></p>",
                unsafe_allow_html=True
            )


def init_session_state():
    """
    初始化会话状态
    """
    if "current_kid_id" not in st.session_state:
        st.session_state["current_kid_id"] = None
    if "current_kid_name" not in st.session_state:
        st.session_state["current_kid_name"] = None
    if "current_song" not in st.session_state:
        st.session_state["current_song"] = None
    if "current_book" not in st.session_state:
        st.session_state["current_book"] = None
    if "current_page" not in st.session_state:
        st.session_state["current_page"] = 1
    if "words_show_text" not in st.session_state:
        st.session_state["words_show_text"] = True

    # 使用时长控制相关状态
    if "session_start_time" not in st.session_state:
        st.session_state["session_start_time"] = time.time()
    if "total_used_seconds" not in st.session_state:
        st.session_state["total_used_seconds"] = 0
    if "last_page_load_time" not in st.session_state:
        st.session_state["last_page_load_time"] = time.time()
    if "time_limit_reached" not in st.session_state:
        st.session_state["time_limit_reached"] = False
    if "time_extended" not in st.session_state:
        st.session_state["time_extended"] = False
    if "extended_minutes" not in st.session_state:
        st.session_state["extended_minutes"] = 0

    # 新手引导状态
    if "first_visit_done" not in st.session_state:
        st.session_state["first_visit_done"] = False
    if "show_help_guide" not in st.session_state:
        st.session_state["show_help_guide"] = False

    # 页面切换状态缓存（减少rerun）
    if "pending_page_switch" not in st.session_state:
        st.session_state["pending_page_switch"] = None
    if "pending_toast" not in st.session_state:
        st.session_state["pending_toast"] = None


def update_usage_time():
    """
    更新使用时长计时器
    记录每次页面加载时间，累计计算使用时长
    """
    current_time = time.time()
    last_load = st.session_state.get("last_page_load_time", current_time)

    # 计算自上次加载以来的时间差（秒）
    elapsed = current_time - last_load

    # 防止异常大的时间差（如浏览器休眠后恢复）
    if 0 < elapsed < 300:  # 最多计算5分钟
        st.session_state["total_used_seconds"] += elapsed

    # 更新最后加载时间
    st.session_state["last_page_load_time"] = current_time


def check_time_limit():
    """
    检查是否达到时长限制

    返回:
        (是否达到限制, 限制时长分钟, 已使用时长秒数)
    """
    db = DBManager()
    limit_minutes = int(db.get_config("duration_limit", str(DEFAULT_DURATION_LIMIT)))

    # 如果已延长时间，加上延长的时间
    if st.session_state.get("time_extended"):
        limit_minutes += st.session_state.get("extended_minutes", 0)

    limit_seconds = limit_minutes * 60
    used_seconds = st.session_state.get("total_used_seconds", 0)

    is_reached = used_seconds >= limit_seconds

    if is_reached and not st.session_state.get("time_limit_reached"):
        st.session_state["time_limit_reached"] = True
        # 记录时长锁定日志
        log_duration_lock(limit_minutes, used_seconds)

    return is_reached, limit_minutes, used_seconds


def show_time_lock_screen(limit_minutes, used_seconds):
    """
    显示全屏锁屏界面
    当达到时长限制时显示

    参数:
        limit_minutes: 限制时长（分钟）
        used_seconds: 已使用时长（秒）
    """
    used_formatted = format_duration(int(used_seconds))

    st.markdown(
        f"""
        <div class="time-lock-overlay">
            <div class="time-lock-content">
                <div class="time-lock-title">⏰ 今日使用时间已到</div>
                <div class="time-lock-message">
                    宝贝，今天已经玩了很久啦<br>
                    让眼睛休息一下吧！
                </div>
                <div class="time-lock-duration">
                    已使用时长: {used_formatted}
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # 家长解锁表单
    with st.container():
        st.markdown("<br><br><br><br><br><br><br><br><br><br>", unsafe_allow_html=True)
        st.markdown("<br><br><br><br><br><br><br><br><br><br>", unsafe_allow_html=True)
        st.markdown("<br><br><br><br><br><br><br><br><br><br>", unsafe_allow_html=True)

        with st.form("parent_unlock_form"):
            st.markdown("<h3 style='text-align:center; color:#FF6B6B;'>🔓 家长解锁</h3>", unsafe_allow_html=True)
            st.markdown("<p style='text-align:center;'>输入家长密码可临时延长15分钟</p>", unsafe_allow_html=True)

            unlock_password = st.text_input("🔑 家长密码", type="password")
            unlock_submitted = st.form_submit_button("🔓 解锁并延长15分钟", use_container_width=True)

            if unlock_submitted:
                db = DBManager()
                stored_hash = db.get_config("parent_password_hash")
                if stored_hash is None:
                    stored_hash = hash_password("0000")

                if hash_password(unlock_password) == stored_hash:
                    st.session_state["time_limit_reached"] = False
                    st.session_state["time_extended"] = True
                    st.session_state["extended_minutes"] = st.session_state.get("extended_minutes", 0) + 15
                    st.success("✅ 解锁成功！已延长15分钟")
                    st.rerun()
                else:
                    st.error("❌ 密码错误")


def show_duration_progress():
    """
    在侧边栏显示今日已使用时长进度条
    """
    db = DBManager()
    limit_minutes = int(db.get_config("duration_limit", str(DEFAULT_DURATION_LIMIT)))

    # 如果已延长时间，加上延长的时间
    if st.session_state.get("time_extended"):
        limit_minutes += st.session_state.get("extended_minutes", 0)

    used_seconds = st.session_state.get("total_used_seconds", 0)
    used_minutes = used_seconds / 60

    # 计算进度百分比
    progress_pct = min(used_minutes / limit_minutes * 100, 100) if limit_minutes > 0 else 0

    # 根据进度选择颜色
    if progress_pct < 50:
        progress_color = "#4ECDC4"  # 绿色
    elif progress_pct < 80:
        progress_color = "#FF9F43"  # 橙色
    else:
        progress_color = "#FF6B6B"  # 红色

    used_formatted = format_duration(int(used_seconds))
    limit_formatted = f"{limit_minutes}分钟"

    st.markdown(
        f"""
        <div class="duration-progress-container">
            <p style="font-size:16px !important; font-weight:700; margin:0 0 8px 0; color:#666;">
                ⏱️ 今日使用时长
            </p>
            <div class="duration-progress-bar">
                <div class="duration-progress-fill" style="width:{progress_pct}%; background:{progress_color};"></div>
            </div>
            <p class="duration-progress-text">
                {used_formatted} / {limit_formatted} ({progress_pct:.0f}%)
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )


def _handle_pending_toasts():
    """
    处理待显示的toast消息
    用于替代部分st.rerun()的场景
    """
    pending = st.session_state.pop("pending_toast", None)
    if pending:
        st.toast(pending)


def show_error_page(error: Exception):
    """
    显示温馨卡通风格的错误页面

    参数:
        error: 异常对象
    """
    st.markdown(
        """
        <div class="error-page-overlay">
            <div class="error-page-content">
                <div class="error-page-icon">😢</div>
                <div class="error-page-title">哎呀，出错了</div>
                <div class="error-page-message">
                    宝贝，程序遇到了一点小问题<br>
                    请刷新页面再试一次吧！
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # 显示技术详情（折叠）
    with st.expander("🔧 技术详情（家长查看）"):
        st.error(f"错误类型: {type(error).__name__}")
        st.code(str(error))
        st.code(traceback.format_exc())


def main():
    """
    主函数，配置页面和导航
    """
    # 配置页面
    st.set_page_config(**PAGE_CONFIG)

    # 注入温馨卡通风格CSS（集中管理，只注入一次）
    st.markdown(get_all_css(), unsafe_allow_html=True)

    # 初始化会话状态
    init_session_state()

    # 初始化CSRF token
    init_csrf_token()

    # 处理待显示的toast
    _handle_pending_toasts()

    # 更新使用时长
    update_usage_time()

    # 检查时长限制
    is_limit_reached, limit_minutes, used_seconds = check_time_limit()

    # 侧边栏导航
    with st.sidebar:
        st.title(f"🎵 {APP_NAME}")
        st.caption(f"版本: {VERSION}")
        st.divider()

        # 导航菜单
        st.subheader("📍 导航")

        page = st.radio(
            "选择功能",
            [
                "🏠 首页",
                "👶 幼儿档案",
                "🎵 儿歌馆",
                "📚 有声绘本",
                "🔤 单词卡",
                "🎯 主题推荐",
                "📊 学习记录",
                "📝 家长备注",
                "📤 自定义上传",
                "🤖 智能推荐",
                "👨‍👩‍👧‍👦 家长专区",
            ],
            label_visibility="collapsed",
        )

        st.divider()

        # 显示当前幼儿
        if st.session_state.get("current_kid_id") and st.session_state.get("current_kid_name"):
            st.info(f"👶 当前幼儿: {st.session_state['current_kid_name']}")
        else:
            st.warning("⚠️ 未选择幼儿，请在「幼儿档案」中选择")

        # 显示今日使用时长进度条
        show_duration_progress()

        st.divider()

        # 页脚
        st.caption("---")
        st.caption("© 2024 童言稚语播放器")
        st.caption("专为幼儿设计的教育应用")

        # 帮助按钮（可重新查看新手引导）
        st.divider()
        if st.button("📖 帮助与引导", use_container_width=True):
            st.session_state["show_help_guide"] = True

    # 如果达到时长限制且不在家长专区，显示锁屏界面
    if is_limit_reached and page != "👨‍👩‍👧‍👦 家长专区":
        show_time_lock_screen(limit_minutes, used_seconds)
        return

    # 根据选择显示对应页面（使用spinner包装页面切换，带全局异常捕获）
    try:
        if page == "🏠 首页":
            with LoadingState.show("switching"):
                show_home()
        elif page == "👶 幼儿档案":
            with LoadingState.show("loading_db"):
                show_kids_manager()
        elif page == "🎵 儿歌馆":
            with LoadingState.show("loading_db"):
                show_songs_library()
        elif page == "📚 有声绘本":
            with LoadingState.show("loading_db"):
                show_books_library()
        elif page == "🔤 单词卡":
            with LoadingState.show("loading_db"):
                show_words_library()
        elif page == "🎯 主题推荐":
            with LoadingState.show("loading_db"):
                show_themes_recommendation()
        elif page == "📊 学习记录":
            with LoadingState.show("loading_db"):
                show_learning_records()
        elif page == "📝 家长备注":
            with LoadingState.show("loading_db"):
                show_parent_notes()
        elif page == "📤 自定义上传":
            with LoadingState.show("loading_db"):
                show_upload_manager()
        elif page == "🤖 智能推荐":
            with LoadingState.show("loading_db"):
                show_smart_recommendation()
        elif page == "👨‍👩‍👧‍👦 家长专区":
            with LoadingState.show("switching"):
                show_parent_zone()
    except Exception as e:
        # 全局异常捕获 - 记录错误日志并显示温馨错误页面
        log_error(
            f"页面渲染异常 - 页面: {page}, 错误: {str(e)}",
            module="app",
            exc_info=True
        )
        show_error_page(e)


def _show_welcome_guide(force_show: bool = False):
    """
    显示新手引导欢迎弹窗

    参数:
        force_show: 是否强制显示（帮助按钮触发时为True）
    """
    with st.expander("🌟 欢迎来到童言稚语播放器！", expanded=True):
        # 欢迎语和软件简介
        st.markdown(
            """
            <div style="
                background: linear-gradient(135deg, #FFF8DC, #FFE4E1, #E0FFFF);
                border-radius: 20px;
                padding: 30px;
                text-align: center;
                border: 3px solid #FFB6C1;
                margin-bottom: 20px;
            ">
                <div style="font-size: 60px; margin-bottom: 10px;">🎵👶🌟</div>
                <h2 style="color: #FF6B6B; margin: 0 0 10px 0;">欢迎来到童言稚语播放器！</h2>
                <p style="font-size: 18px; color: #666; margin: 0;">
                    专为 0-6 岁幼儿设计的多媒体学习播放器<br>
                    让宝贝在快乐中学习和成长
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.divider()

        # 4步快速上手指南
        st.markdown("### 🚀 四步快速上手指南")

        # 步骤1
        st.markdown(
            """
            <div style="
                background: rgba(255, 255, 255, 0.85);
                border-radius: 16px;
                padding: 20px;
                border: 2px solid #FF6B6B;
                margin-bottom: 12px;
            ">
                <div style="display: flex; align-items: center;">
                    <span style="font-size: 36px; margin-right: 16px;">👶</span>
                    <div>
                        <h4 style="color: #FF6B6B; margin: 0 0 4px 0;">第 1 步：添加宝贝档案</h4>
                        <p style="font-size: 16px; color: #666; margin: 0;">
                            在「幼儿档案」中添加宝贝的姓名、昵称和出生年份，系统会根据年龄推荐适合的内容
                        </p>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # 步骤2
        st.markdown(
            """
            <div style="
                background: rgba(255, 255, 255, 0.85);
                border-radius: 16px;
                padding: 20px;
                border: 2px solid #4ECDC4;
                margin-bottom: 12px;
            ">
                <div style="display: flex; align-items: center;">
                    <span style="font-size: 36px; margin-right: 16px;">📚</span>
                    <div>
                        <h4 style="color: #4ECDC4; margin: 0 0 4px 0;">第 2 步：浏览学习内容</h4>
                        <p style="font-size: 16px; color: #666; margin: 0;">
                            在「儿歌馆」「有声绘本」「单词卡」中探索丰富的中英文学习资源，边听边学
                        </p>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # 步骤3
        st.markdown(
            """
            <div style="
                background: rgba(255, 255, 255, 0.85);
                border-radius: 16px;
                padding: 20px;
                border: 2px solid #FF9F43;
                margin-bottom: 12px;
            ">
                <div style="display: flex; align-items: center;">
                    <span style="font-size: 36px; margin-right: 16px;">📝</span>
                    <div>
                        <h4 style="color: #FF9F43; margin: 0 0 4px 0;">第 3 步：记录成长点滴</h4>
                        <p style="font-size: 16px; color: #666; margin: 0;">
                            使用「家长备注」记录宝贝的成长观察和精彩瞬间，「学习记录」自动追踪学习进度
                        </p>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # 步骤4
        st.markdown(
            """
            <div style="
                background: rgba(255, 255, 255, 0.85);
                border-radius: 16px;
                padding: 20px;
                border: 2px solid #9B59B6;
                margin-bottom: 12px;
            ">
                <div style="display: flex; align-items: center;">
                    <span style="font-size: 36px; margin-right: 16px;">⚙️</span>
                    <div>
                        <h4 style="color: #9B59B6; margin: 0 0 4px 0;">第 4 步：设置家长控制</h4>
                        <p style="font-size: 16px; color: #666; margin: 0;">
                            在「家长专区」设置使用时长限制、管理密码，保护宝贝的用眼健康
                        </p>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.divider()

        # "开始使用"按钮
        if st.button("🌈 开始使用童言稚语播放器！", type="primary", use_container_width=True):
            st.session_state["first_visit_done"] = True
            st.session_state["show_help_guide"] = False
            st.rerun()


def show_home():
    """
    显示首页
    """
    st.title(f"🎵 欢迎来到{APP_NAME}")
    st.caption(f"版本 {VERSION} | 专为幼儿设计的多媒体学习播放器")

    # 首次访问时显示新手引导弹窗
    if not st.session_state.get("first_visit_done", False):
        _show_welcome_guide()

    # 用户主动点击帮助按钮时显示引导
    if st.session_state.get("show_help_guide", False):
        _show_welcome_guide(force_show=True)

    st.divider()

    # 欢迎信息
    st.markdown("""
    ### 🌟 功能介绍

    **童言稚语播放器**是一款专为幼儿设计的教育应用，帮助家长：

    - 👶 **管理幼儿档案** - 记录宝贝的成长信息
    - 🎵 **儿歌馆** - 丰富的中英文儿歌资源
    - 📚 **有声绘本** - 互动式绘本阅读体验
    - 🔤 **单词卡** - 图文结合的词汇学习
    - 🎯 **主题推荐** - 按年龄推荐适合内容
    - 📊 **学习记录** - 追踪学习进度和时长
    - 📝 **家长备注** - 记录成长观察笔记
    - 📤 **自定义上传** - 上传家庭专属内容
    - 🤖 **智能推荐** - 基于学习习惯的个性化推荐
    - 👨‍👩‍👧‍👦 **家长专区** - 设置和管理功能

    ### 🚀 快速开始

    1. 在侧边栏选择 **"幼儿档案"** 添加您的宝贝
    2. 浏览 **"儿歌馆"**、**"有声绘本"** 或 **"单词卡"**
    3. 使用 **"智能推荐"** 获取个性化内容
    4. 在 **"家长专区"** 管理设置和查看统计
    """)

    st.divider()

    # 功能卡片
    st.subheader("📂 功能快捷入口")

    col1, col2, col3 = st.columns(3)

    with col1:
        with st.container(border=True):
            st.markdown("### 🎵 儿歌馆")
            st.markdown("经典儿歌、英文儿歌、睡前音乐")
            if st.button("进入儿歌馆 🎶", key="home_songs"):
                st.session_state["page"] = "🎵 儿歌馆"
                st.toast("🚀 正在前往儿歌馆...")
                st.rerun()

    with col2:
        with st.container(border=True):
            st.markdown("### 📚 有声绘本")
            st.markdown("童话故事、科普绘本、国学经典")
            if st.button("进入绘本馆 📖", key="home_books"):
                st.session_state["page"] = "📚 有声绘本"
                st.toast("🚀 正在前往绘本馆...")
                st.rerun()

    with col3:
        with st.container(border=True):
            st.markdown("### 🤖 智能推荐")
            st.markdown("基于学习记录的个性化推荐")
            if st.button("查看推荐 ⭐", key="home_recommend"):
                st.session_state["page"] = "🤖 智能推荐"
                st.toast("🚀 正在前往智能推荐...")
                st.rerun()

    st.divider()

    # 使用提示
    st.info("💡 **提示**: 首次使用请先在 \"幼儿档案\"中添加宝贝信息，以获得更好的个性化体验。")

    st.caption("---")
    st.caption("童言稚语播放器 - 让学习变得有趣 🌈")


if __name__ == "__main__":
    main()
