"""
家长专区模块
提供家长控制和管理功能
包含登录失败次数限制和锁定机制、审计日志查看

v1.6.0 - 拆分大函数、集成常量和CSRF防护
"""

import streamlit as st
import time
from datetime import datetime, timedelta

from database.db_manager import DBManager
from config import DEFAULT_DURATION_LIMIT, MAX_KIDS_COUNT, VERSION
from utils.helpers import hash_password
from utils.logger import log_info, log_warning, log_error
from utils.audit_logger import (
    log_login_success, log_login_fail, log_password_change,
    log_password_reset, log_data_delete, log_duration_limit_change,
    query_audit_logs, get_audit_log_summary, AuditEventType,
)
from utils.csrf import add_csrf_hidden_field, verify_form_csrf, refresh_csrf_token
from constants import (
    PAGE_PARENT, DESC_PARENT,
    MSG_PASSWORD_CHANGED, MSG_LOGIN_SUCCESS, MSG_LOCKED, MSG_LOCKED_DETAIL,
    MSG_RESET_SUCCESS, MSG_SAVE_SUCCESS, MSG_DELETE_SUCCESS,
    MSG_OLD_PASSWORD_REQUIRED, MSG_NEW_PASSWORD_REQUIRED,
    MSG_PASSWORD_TOO_SHORT, MSG_PASSWORD_MISMATCH, MSG_OLD_PASSWORD_WRONG,
    MSG_CONFIRM_TEXT_WRONG, MSG_KID_NAME_MISMATCH, MSG_BIRTH_YEAR_MISMATCH,
    BTN_SAVE, BTN_CANCEL, BTN_BACK,
    FORM_OLD_PASSWORD, FORM_NEW_PASSWORD, FORM_CONFIRM_PASSWORD,
    FORM_PARENT_PASSWORD,
    LOADING_SAVE, LOADING_CHANGE_PWD, LOADING_RESET_PWD, LOADING_VERIFY,
    LOADING_CLEAR, LOADING_STATS,
    ERR_NO_KIDS, ERR_KID_NOT_FOUND,
)

# 默认密码
DEFAULT_PASSWORD = "0000"

# 登录安全配置
MAX_LOGIN_FAIL_COUNT = 5       # 最大连续登录失败次数
LOCK_DURATION_MINUTES = 15     # 锁定时长（分钟）


def _init_login_security():
    """
    初始化登录安全相关的session_state
    """
    if "login_fail_count" not in st.session_state:
        st.session_state["login_fail_count"] = 0
    if "login_lock_time" not in st.session_state:
        st.session_state["login_lock_time"] = None  # 锁定开始时间


def _is_locked() -> bool:
    """
    检查当前是否处于锁定状态

    返回:
        True 表示仍在锁定中，False 表示未锁定或锁定已过期
    """
    lock_time = st.session_state.get("login_lock_time")
    if lock_time is None:
        return False

    # 检查锁定是否已过期
    elapsed = time.time() - lock_time
    if elapsed >= LOCK_DURATION_MINUTES * 60:
        # 锁定已过期，重置状态
        st.session_state["login_fail_count"] = 0
        st.session_state["login_lock_time"] = None
        return False

    return True


def _get_remaining_lock_seconds() -> int:
    """
    获取剩余锁定秒数

    返回:
        剩余锁定秒数
    """
    lock_time = st.session_state.get("login_lock_time")
    if lock_time is None:
        return 0
    elapsed = time.time() - lock_time
    remaining = LOCK_DURATION_MINUTES * 60 - elapsed
    return max(0, int(remaining))


def _record_login_fail():
    """
    记录一次登录失败
    如果达到最大失败次数，触发锁定
    """
    st.session_state["login_fail_count"] = st.session_state.get("login_fail_count", 0) + 1

    # 检查是否达到最大失败次数
    if st.session_state["login_fail_count"] >= MAX_LOGIN_FAIL_COUNT:
        st.session_state["login_lock_time"] = time.time()


def _reset_login_fail():
    """
    重置登录失败计数（登录成功时调用）
    """
    st.session_state["login_fail_count"] = 0
    st.session_state["login_lock_time"] = None


def _show_lock_screen():
    """
    显示登录锁定界面（温馨卡通风格）
    """
    remaining_seconds = _get_remaining_lock_seconds()
    remaining_minutes = remaining_seconds // 60
    remaining_secs = remaining_seconds % 60

    st.markdown(
        f"""
        <div style="
            background: linear-gradient(135deg, rgba(255,255,255,0.95), rgba(255,228,225,0.95));
            border-radius: 30px;
            border: 4px solid #FF6B6B;
            padding: 50px 40px;
            text-align: center;
            box-shadow: 0 12px 40px rgba(255, 107, 107, 0.3);
            margin: 20px auto;
            max-width: 500px;
        ">
            <div style="font-size: 80px; margin-bottom: 20px;">🔒</div>
            <h2 style="color: #FF6B6B; font-size: 28px; margin: 0 0 16px 0;">
                登录已暂时锁定
            </h2>
            <p style="font-size: 18px; color: #666; margin: 0 0 24px 0;">
                由于连续多次密码输入错误，<br>
                为了保护账户安全，登录已暂时锁定
            </p>
            <div style="
                background: linear-gradient(135deg, #FFF8DC, #E0FFFF);
                border-radius: 20px;
                padding: 24px;
                border: 3px solid #4ECDC4;
                margin: 0 auto;
                max-width: 300px;
            ">
                <p style="font-size: 16px; color: #888; margin: 0 0 8px 0;">
                    ⏰ 剩余锁定时间
                </p>
                <p style="font-size: 42px; color: #4ECDC4; font-weight: 700; margin: 0;">
                    {remaining_minutes:02d}:{remaining_secs:02d}
                </p>
            </div>
            <p style="font-size: 14px; color: #aaa; margin-top: 20px;">
                请等待锁定结束后再试，或通过"忘记密码"功能重置
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 如果锁定已过期，显示刷新按钮
    if remaining_seconds <= 0:
        if st.button("🔓 锁定已结束，点击重新登录", use_container_width=True):
            _reset_login_fail()
            st.rerun()


def show_parent_zone():
    """
    显示家长专区界面（主入口）
    """
    st.header(PAGE_PARENT)
    st.caption(DESC_PARENT)

    # 初始化登录安全状态
    _init_login_security()

    # 简单的家长验证
    if "parent_authenticated" not in st.session_state:
        st.session_state["parent_authenticated"] = False

    if "force_change_password" not in st.session_state:
        st.session_state["force_change_password"] = False

    db = DBManager()

    # 检查是否需要强制修改密码
    if st.session_state.get("parent_authenticated") and st.session_state.get("force_change_password"):
        _show_change_password_form(db, force=True)
        return

    if not st.session_state["parent_authenticated"]:
        _show_login_section(db)
        return

    # 已认证 - 显示管理功能
    _show_management_panel(db)


def _show_login_section(db: DBManager):
    """
    显示登录区域（含锁定检查和忘记密码入口）

    参数:
        db: 数据库管理器实例
    """
    # 检查是否显示重置密码界面
    if st.session_state.get("show_reset_password"):
        _show_reset_password_form(db)
        return

    # 检查是否处于锁定状态
    if _is_locked():
        _show_lock_screen()
        # 锁定期间仍可使用忘记密码功能
        st.divider()
        st.markdown("<p style='text-align:center;'>", unsafe_allow_html=True)
        if st.button("🔑 忘记密码？通过幼儿信息重置", use_container_width=True):
            st.session_state["show_reset_password"] = True
            st.rerun()
        st.markdown("</p>", unsafe_allow_html=True)
        return

    with st.container(border=True):
        st.markdown("<h3 style='color:#FF6B6B; text-align:center;'>🔒 家长验证</h3>", unsafe_allow_html=True)
        st.markdown("<p style='text-align:center; font-size:18px;'>请输入家长密码以进入管理界面</p>", unsafe_allow_html=True)

        # 显示剩余尝试次数
        fail_count = st.session_state.get("login_fail_count", 0)
        remaining_attempts = MAX_LOGIN_FAIL_COUNT - fail_count
        if fail_count > 0:
            st.markdown(
                f"<p style='text-align:center; font-size:14px; color:#FF9F43;'>"
                f"⚠️ 已连续失败 {fail_count} 次，还剩 {remaining_attempts} 次尝试机会</p>",
                unsafe_allow_html=True,
            )

        with st.form("auth_form"):
            password = st.text_input(FORM_PARENT_PASSWORD, type="password", placeholder="默认密码: 0000")
            submitted = st.form_submit_button("🔓 验证")

            if submitted:
                _handle_login(db, password)

        # 忘记密码/重置密码链接
        st.markdown("<p style='text-align:center; margin-top:16px;'>", unsafe_allow_html=True)
        if st.button("🔑 忘记密码？通过幼儿信息重置", use_container_width=True):
            st.session_state["show_reset_password"] = True
            st.rerun()
        st.markdown("</p>", unsafe_allow_html=True)


def _handle_login(db: DBManager, password: str):
    """
    处理登录验证逻辑

    参数:
        db: 数据库管理器实例
        password: 输入的密码
    """
    # 验证密码
    stored_hash = db.get_config("parent_password_hash")
    if stored_hash is None:
        # 首次使用，使用默认密码
        stored_hash = hash_password(DEFAULT_PASSWORD)
        db.set_config("parent_password_hash", stored_hash)
        db.set_config("password_changed", "0")

    if hash_password(password) == stored_hash:
        st.session_state["parent_authenticated"] = True
        # 登录成功，重置失败计数
        _reset_login_fail()
        log_info("家长登录成功", module="auth")
        # 记录审计日志
        log_login_success()

        # 检查是否需要强制修改密码
        password_changed = db.get_config("password_changed", "0")
        if password_changed == "0" and password == DEFAULT_PASSWORD:
            st.session_state["force_change_password"] = True
            st.warning("⚠️ 首次登录，请修改默认密码！")
            st.rerun()
        else:
            st.success("✅ 验证成功！")
            st.rerun()
    else:
        # 登录失败，记录失败次数
        _record_login_fail()
        current_fail = st.session_state.get("login_fail_count", 0)
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if current_fail >= MAX_LOGIN_FAIL_COUNT:
            log_warning(
                f"登录失败次数过多，账户已锁定15分钟 - 时间: {current_time}",
                module="auth"
            )
            log_login_fail(reason="密码错误次数过多，账户已锁定")
            st.error(f"❌ {MSG_LOCKED_DETAIL}")
            st.rerun()
        else:
            remaining = MAX_LOGIN_FAIL_COUNT - current_fail
            log_warning(
                f"登录失败 - 时间: {current_time}, 剩余尝试次数: {remaining}",
                module="auth"
            )
            log_login_fail(reason="密码错误")
            st.error(f"❌ 密码错误，还剩 {remaining} 次尝试机会")


def _show_management_panel(db: DBManager):
    """
    显示已认证后的管理面板

    参数:
        db: 数据库管理器实例
    """
    # 退出登录
    col1, col2 = st.columns([4, 1])
    with col2:
        if st.button("🚪 退出家长模式", use_container_width=True):
            st.session_state["parent_authenticated"] = False
            st.session_state["force_change_password"] = False
            st.rerun()

    st.divider()

    # 系统信息
    _show_system_info(db)

    # 时长限制设置
    _show_duration_settings(db)

    # 密码管理
    _show_password_section(db)

    # 数据管理
    _show_data_management(db)

    # 审计日志查看
    _show_audit_log_viewer()

    # 危险操作
    _show_danger_zone(db)


def _show_system_info(db: DBManager):
    """
    显示系统信息面板

    参数:
        db: 数据库管理器实例
    """
    st.subheader("ℹ️ 系统信息")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("📦 版本", VERSION)
    with col2:
        with st.spinner(LOADING_STATS):
            kids_count = len(db.get_all_kids())
        st.metric("👶 幼儿数量", f"{kids_count}/{MAX_KIDS_COUNT}")
    with col3:
        st.metric("⏱️ 默认时长限制", f"{DEFAULT_DURATION_LIMIT}分钟")


def _show_duration_settings(db: DBManager):
    """
    显示时长限制设置

    参数:
        db: 数据库管理器实例
    """
    st.divider()
    st.subheader("⚙️ 时长限制设置")

    current_limit = db.get_config("duration_limit", str(DEFAULT_DURATION_LIMIT))
    new_limit = st.number_input(
        "⏱️ 单次播放时长限制（分钟）",
        min_value=5,
        max_value=60,
        value=int(current_limit),
    )

    if st.button(f"💾 {BTN_SAVE}设置", use_container_width=True):
        with st.spinner(LOADING_SAVE):
            old_limit = int(current_limit)
            db.set_config("duration_limit", str(new_limit))
        # 记录审计日志
        log_duration_limit_change(old_value=old_limit, new_value=new_limit)
        st.success(MSG_SAVE_SUCCESS)
        st.toast("⏱️ 时长限制已更新！")


def _show_password_section(db: DBManager):
    """
    显示密码管理区域

    参数:
        db: 数据库管理器实例
    """
    st.divider()
    st.subheader("🔐 密码管理")

    with st.expander("🔑 修改家长密码"):
        _show_change_password_form(db, force=False)


def _show_data_management(db: DBManager):
    """
    显示数据管理统计

    参数:
        db: 数据库管理器实例
    """
    st.divider()
    st.subheader("💾 数据管理")

    col1, col2 = st.columns(2)

    with col1:
        with st.container(border=True):
            st.markdown("<h4 style='color:#FF6B6B;'>📊 学习记录统计</h4>", unsafe_allow_html=True)
            with st.spinner(LOADING_STATS):
                logs_count = db.query_one("SELECT COUNT(*) as count FROM learning_log")
            st.metric("📝 总记录数", logs_count["count"] if logs_count else 0)

    with col2:
        with st.container(border=True):
            st.markdown("<h4 style='color:#4ECDC4;'>📋 观察记录统计</h4>", unsafe_allow_html=True)
            with st.spinner(LOADING_STATS):
                obs_count = db.query_one("SELECT COUNT(*) as count FROM observations")
            st.metric("📝 总备注数", obs_count["count"] if obs_count else 0)


def _show_danger_zone(db: DBManager):
    """
    显示危险操作区域（数据清理）

    参数:
        db: 数据库管理器实例
    """
    st.divider()
    st.subheader("⚠️ 危险操作")

    with st.expander("🗑️ 数据清理"):
        st.warning("⚠️ 以下操作不可恢复，请谨慎操作！")

        col1, col2 = st.columns(2)

        with col1:
            with st.container(border=True):
                st.markdown("<h4 style='color:#FF6B6B;'>🗑️ 清空学习记录</h4>", unsafe_allow_html=True)
                confirm1 = st.text_input(MSG_CONFIRM_TEXT_WRONG, key="confirm_logs")
                if st.button("🗑️ 清空所有学习记录", type="primary", use_container_width=True):
                    if confirm1 == "确认删除":
                        with st.spinner(LOADING_CLEAR):
                            db.query("DELETE FROM learning_log")
                        log_data_delete(delete_type="学习记录")
                        st.success(MSG_DELETE_SUCCESS)
                        st.toast("🗑️ 学习记录已清空！")
                        st.rerun()
                    else:
                        st.error(MSG_CONFIRM_TEXT_WRONG)

        with col2:
            with st.container(border=True):
                st.markdown("<h4 style='color:#FF6B6B;'>🗑️ 清空观察记录</h4>", unsafe_allow_html=True)
                confirm2 = st.text_input(MSG_CONFIRM_TEXT_WRONG, key="confirm_obs")
                if st.button("🗑️ 清空所有观察记录", type="primary", use_container_width=True):
                    if confirm2 == "确认删除":
                        with st.spinner(LOADING_CLEAR):
                            db.query("DELETE FROM observations")
                        log_data_delete(delete_type="观察记录")
                        st.success(MSG_DELETE_SUCCESS)
                        st.toast("🗑️ 观察记录已清空！")
                        st.rerun()
                    else:
                        st.error(MSG_CONFIRM_TEXT_WRONG)


def _show_change_password_form(db: DBManager, force: bool = False):
    """
    显示修改密码表单

    参数:
        db: 数据库管理器实例
        force: 是否为强制修改密码模式
    """
    if force:
        st.markdown("<h3 style='color:#FF6B6B; text-align:center;'>🔐 首次登录 - 请修改密码</h3>", unsafe_allow_html=True)
        st.warning("⚠️ 为了安全起见，请修改默认密码")
    else:
        st.markdown("<h4 style='color:#FF6B6B;'>🔐 修改家长密码</h4>", unsafe_allow_html=True)

    with st.form("change_password_form"):
        add_csrf_hidden_field()

        if not force:
            old_password = st.text_input(FORM_OLD_PASSWORD, type="password")
        new_password = st.text_input(FORM_NEW_PASSWORD, type="password", placeholder="请输入新密码")
        confirm_password = st.text_input(FORM_CONFIRM_PASSWORD, type="password", placeholder="请再次输入新密码")

        submitted = st.form_submit_button("💾 修改密码", use_container_width=True)

        if submitted:
            _handle_password_change(db, force, old_password if not force else None,
                                     new_password, confirm_password)

    # 强制模式下不显示取消按钮
    if not force:
        if st.button(f"❌ {BTN_CANCEL}", use_container_width=True):
            st.rerun()


def _handle_password_change(db: DBManager, force: bool, old_password, new_password, confirm_password):
    """
    处理密码修改逻辑

    参数:
        db: 数据库管理器实例
        force: 是否为强制修改模式
        old_password: 旧密码
        new_password: 新密码
        confirm_password: 确认新密码
    """
    # CSRF验证
    if not verify_form_csrf():
        st.error("安全验证失败，请刷新页面后重试")
        return

    # 验证当前密码（非强制模式下）
    if not force:
        if not old_password:
            st.error(MSG_OLD_PASSWORD_REQUIRED)
            return
        stored_hash = db.get_config("parent_password_hash", hash_password(DEFAULT_PASSWORD))
        if hash_password(old_password) != stored_hash:
            st.error(MSG_OLD_PASSWORD_WRONG)
            return

    # 验证新密码
    if not new_password:
        st.error(MSG_NEW_PASSWORD_REQUIRED)
        return

    if len(new_password) < 4:
        st.error(MSG_PASSWORD_TOO_SHORT)
        return

    if new_password != confirm_password:
        st.error(MSG_PASSWORD_MISMATCH)
        return

    # 保存新密码
    with st.spinner(LOADING_CHANGE_PWD):
        new_hash = hash_password(new_password)
        db.set_config("parent_password_hash", new_hash)
        db.set_config("password_changed", "1")

    log_info("家长密码修改成功", module="auth")
    log_password_change()
    st.session_state["force_change_password"] = False
    st.success(MSG_PASSWORD_CHANGED)
    st.toast("🔐 密码已修改！")

    # 刷新CSRF token
    refresh_csrf_token()
    st.rerun()


def _show_reset_password_form(db: DBManager):
    """
    显示重置密码表单（通过验证幼儿信息）

    参数:
        db: 数据库管理器实例
    """
    st.markdown("<h3 style='color:#FF6B6B; text-align:center;'>🔑 重置家长密码</h3>", unsafe_allow_html=True)
    st.info("💡 请验证幼儿信息以重置密码。重置后密码将恢复为 '0000'，登录后需要重新修改。")

    with st.spinner("🐰 正在加载幼儿列表..."):
        kids = db.get_all_kids()

    if not kids:
        st.warning(ERR_NO_KIDS)
        if st.button(f"⬅️ {BTN_BACK}登录", use_container_width=True):
            st.session_state["show_reset_password"] = False
            st.rerun()
        return

    with st.form("reset_password_form"):
        add_csrf_hidden_field()

        # 选择幼儿
        kid_options = {k["id"]: f"👶 {k['name']}" for k in kids}
        selected_kid_id = st.selectbox(
            "👶 选择幼儿",
            options=list(kid_options.keys()),
            format_func=lambda x: kid_options[x],
        )

        # 输入幼儿姓名验证
        verify_name = st.text_input("✏️ 请输入该幼儿的姓名", placeholder="用于验证身份")

        # 输入出生年份验证
        verify_birth_year = st.number_input(
            "🎂 请输入该幼儿的出生年份",
            min_value=2015,
            max_value=datetime.now().year,
            value=2020,
        )

        submitted = st.form_submit_button("🔓 验证并重置密码", use_container_width=True)

        if submitted:
            _handle_password_reset(db, selected_kid_id, verify_name, verify_birth_year)

    if st.button(f"⬅️ {BTN_BACK}登录", use_container_width=True):
        st.session_state["show_reset_password"] = False
        st.rerun()


def _handle_password_reset(db: DBManager, selected_kid_id: int, verify_name: str, verify_birth_year: int):
    """
    处理密码重置逻辑

    参数:
        db: 数据库管理器实例
        selected_kid_id: 选中的幼儿ID
        verify_name: 验证用的幼儿姓名
        verify_birth_year: 验证用的出生年份
    """
    # CSRF验证
    if not verify_form_csrf():
        st.error("安全验证失败，请刷新页面后重试")
        return

    # 获取选中的幼儿信息
    with st.spinner(LOADING_VERIFY):
        kid = db.get_kid(selected_kid_id)
    if not kid:
        st.error(ERR_KID_NOT_FOUND)
        return

    # 验证信息
    if kid["name"] != verify_name.strip():
        st.error(MSG_KID_NAME_MISMATCH)
        return

    if kid["birth_year"] != int(verify_birth_year):
        st.error(MSG_BIRTH_YEAR_MISMATCH)
        return

    # 重置密码为默认值
    with st.spinner(LOADING_RESET_PWD):
        default_hash = hash_password(DEFAULT_PASSWORD)
        db.set_config("parent_password_hash", default_hash)
        db.set_config("password_changed", "0")

    # 重置登录失败计数
    _reset_login_fail()

    # 记录审计日志
    log_password_reset(method="幼儿信息验证")

    st.session_state["show_reset_password"] = False
    st.success(MSG_RESET_SUCCESS)
    st.toast("🔑 密码重置成功！")

    # 刷新CSRF token
    refresh_csrf_token()
    st.rerun()


def _show_audit_log_viewer():
    """
    显示审计日志查看界面
    提供按时间范围和事件类型筛选功能
    """
    # 筛选条件
    col1, col2, col3 = st.columns(3)

    with col1:
        time_range = st.selectbox(
            "📅 时间范围",
            ["最近7天", "最近30天", "今天", "全部"],
            key="audit_time_range",
        )

    with col2:
        event_type_options = ["全部"] + [et.value for et in AuditEventType]
        selected_event_type = st.selectbox(
            "📋 事件类型",
            event_type_options,
            key="audit_event_type",
        )

    with col3:
        limit = st.number_input(
            "📊 显示条数",
            min_value=10,
            max_value=500,
            value=50,
            step=10,
            key="audit_limit",
        )

    # 计算时间范围
    end_time = datetime.now()
    if time_range == "最近7天":
        start_time = end_time - timedelta(days=7)
    elif time_range == "最近30天":
        start_time = end_time - timedelta(days=30)
    elif time_range == "今天":
        start_time = end_time.replace(hour=0, minute=0, second=0, microsecond=0)
    else:
        start_time = None

    # 事件类型过滤
    event_type_filter = None
    if selected_event_type != "全部":
        for et in AuditEventType:
            if et.value == selected_event_type:
                event_type_filter = et
                break

    # 查询日志
    with st.spinner(LOADING_AUDIT):
        logs = query_audit_logs(
            start_time=start_time,
            end_time=end_time if time_range != "全部" else None,
            event_type=event_type_filter,
            limit=limit,
        )

    # 显示汇总统计
    with st.spinner(LOADING_STATS):
        summary = get_audit_log_summary(days=7)

    if summary["total_events"] > 0:
        with st.container(border=True):
            st.markdown("<h4 style='color:#4ECDC4;'>📊 最近7天统计</h4>", unsafe_allow_html=True)
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("📋 总事件数", summary["total_events"])
            with col2:
                st.metric("❌ 登录失败", summary["login_fail_count"])
            with col3:
                st.metric("📅 统计范围", "7天")

    # 显示日志表格
    st.markdown("<h4 style='color:#FF6B6B;'>📋 审计日志记录</h4>", unsafe_allow_html=True)

    if logs:
        # 使用DataFrame显示
        import pandas as pd
        df = pd.DataFrame(logs)
        df.columns = ["时间", "事件类型", "用户", "详情", "IP地址"]

        # 根据事件类型设置颜色标记
        def _color_event_type(val):
            if val == "登录失败":
                return "color: #FF6B6B; font-weight: bold;"
            elif val == "登录成功":
                return "color: #4ECDC4;"
            elif val in ["密码修改", "密码重置"]:
                return "color: #FF9F43; font-weight: bold;"
            elif val in ["数据删除", "时长限制修改"]:
                return "color: #9B59B6;"
            return ""

        styled_df = df.style.applymap(_color_event_type, subset=["事件类型"])
        st.dataframe(styled_df, use_container_width=True, hide_index=True)

        st.caption(f"📊 共显示 {len(logs)} 条记录")
    else:
        st.info("📋 暂无审计日志记录")
