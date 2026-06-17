"""
幼儿档案管理模块
管理幼儿的基本信息、档案和当前选择
使用温馨卡通风格UI，适合家长操作

v1.6.0 - 拆分大函数、集成常量和CSRF防护
"""

import streamlit as st
from datetime import datetime

from database.db_manager import DBManager
from config import MAX_KIDS_COUNT, CATEGORY_COLORS
from utils.helpers import calculate_age, safe_filename
from utils.csrf import add_csrf_hidden_field, verify_form_csrf, refresh_csrf_token
from constants import (
    PAGE_KIDS, DESC_KIDS, LOADING_KIDS, LOADING_KID_INFO, LOADING_AVATAR,
    LOADING_SAVE, LOADING_ADDING, LOADING_DELETE,
    MSG_SAVE_SUCCESS, MSG_DELETE_SUCCESS, MSG_ADD_SUCCESS, MSG_UPDATE_SUCCESS,
    MSG_DELETE_CONFIRM, MSG_NAME_REQUIRED, ERR_MAX_KIDS_REACHED, ERR_KID_NOT_FOUND,
    BTN_SAVE, BTN_CANCEL, BTN_EDIT, BTN_DELETE, BTN_CONFIRM,
    FORM_KID_NAME, FORM_KID_NICKNAME, FORM_KID_BIRTH_YEAR, FORM_KID_AVATAR,
    ERR_NO_KIDS,
)


# ==================== 模块级常量 ====================
# 默认头像emoji列表（当没有上传头像时使用）
DEFAULT_AVATARS = ["👶", "🧒", "👧", "🧑"]

# 温馨配色
PRIMARY_COLOR = CATEGORY_COLORS.get("经典儿歌", "#FF6B6B")
SECONDARY_COLOR = CATEGORY_COLORS.get("英文儿歌", "#4ECDC4")


def show_kids_manager():
    """
    显示幼儿档案管理界面（主入口）
    包含：幼儿列表展示、添加/编辑/删除、选择当前幼儿
    """
    # 页面标题
    st.header(PAGE_KIDS)
    st.caption(DESC_KIDS)

    db = DBManager()

    # 获取所有幼儿（带加载提示）
    with st.spinner(LOADING_KIDS):
        kids = db.get_all_kids()

    # 各功能区
    _show_kid_selector(kids)
    _show_kid_list(db, kids)
    _show_kid_delete_confirm(db)
    _show_kid_form(db, kids)


def _show_kid_selector(kids: list):
    """
    显示幼儿选择区 - 选择当前幼儿

    参数:
        kids: 幼儿列表
    """
    st.subheader("🎯 选择当前幼儿")
    st.caption("选择一个宝贝，其他模块将显示该宝贝的专属内容")

    if not kids:
        st.info(ERR_NO_KIDS)
        return

    # 使用大按钮式选择当前幼儿
    cols = st.columns(min(len(kids), 4))
    for idx, kid in enumerate(kids):
        with cols[idx]:
            _render_kid_selector_card(kid, idx)


def _render_kid_selector_card(kid: dict, idx: int):
    """
    渲染单个幼儿选择卡片

    参数:
        kid: 幼儿信息字典
        idx: 索引（用于选择头像emoji）
    """
    is_selected = st.session_state.get("current_kid_id") == kid["id"]

    # 根据是否选中设置不同样式
    if is_selected:
        border_color = PRIMARY_COLOR
        bg_color = f"{PRIMARY_COLOR}22"
        status_icon = "✅"
    else:
        border_color = "#FFE4E1"
        bg_color = "rgba(255, 255, 255, 0.6)"
        status_icon = ""

    # 计算年龄
    age_text = ""
    if kid.get("birth_year"):
        age = calculate_age(kid["birth_year"])
        age_text = f"{age}岁"

    # 显示幼儿卡片
    with st.container(border=True):
        st.markdown(
            f"""
            <div style="text-align:center; padding:8px; background-color:{bg_color}; border-radius:16px;">
                <p style="font-size:48px; margin:0;">{DEFAULT_AVATARS[idx % len(DEFAULT_AVATARS)]}</p>
                <p style="font-size:20px; font-weight:bold; color:{PRIMARY_COLOR}; margin:4px 0;">
                    {status_icon} {kid['name']}
                </p>
                <p style="font-size:14px; color:#888; margin:0;">
                    {kid.get('nickname', '')} {age_text}
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        # 选择按钮
        if not is_selected:
            if st.button(
                "👆 选择",
                key=f"select_kid_{kid['id']}",
                use_container_width=True,
                type="primary"
            ):
                st.session_state["current_kid_id"] = kid["id"]
                st.session_state["current_kid_name"] = kid["name"]
                st.toast(f"🎉 已切换到 {kid['name']}！")
                st.session_state["kid_selected"] = kid["id"]
                st.rerun()
        else:
            st.markdown(
                f"""
                <div style="text-align:center; padding:8px; background-color:{PRIMARY_COLOR};
                            border-radius:16px; color:white; font-weight:bold;">
                    🌟 当前选中
                </div>
                """,
                unsafe_allow_html=True
            )


def _show_kid_list(db: DBManager, kids: list):
    """
    显示幼儿档案详细列表

    参数:
        db: 数据库管理器实例
        kids: 幼儿列表
    """
    if not kids:
        return

    st.divider()
    st.subheader("👨‍👩‍👧‍👦 幼儿档案列表")

    for idx, kid in enumerate(kids):
        with st.container(border=True):
            col1, col2, col3 = st.columns([1, 3, 2])

            with col1:
                # 头像
                if kid.get("avatar"):
                    st.image(kid["avatar"], width=80)
                else:
                    st.markdown(
                        f"<p style='text-align:center; font-size:60px; margin:0;'>{DEFAULT_AVATARS[idx % len(DEFAULT_AVATARS)]}</p>",
                        unsafe_allow_html=True
                    )

            with col2:
                # 基本信息
                st.markdown(
                    f"<h3 style='color:{PRIMARY_COLOR}; margin:4px 0;'>{kid['name']}</h3>",
                    unsafe_allow_html=True
                )
                if kid.get("nickname"):
                    st.markdown(
                        f"<p style='color:#888; font-size:16px;'>💕 昵称: {kid['nickname']}</p>",
                        unsafe_allow_html=True
                    )
                if kid.get("birth_year"):
                    age = calculate_age(kid["birth_year"])
                    birth_info = f"{kid['birth_year']}年出生"
                    st.markdown(
                        f"<p style='color:{SECONDARY_COLOR}; font-size:18px; font-weight:bold;'>"
                        f"🎂 {age} 岁 ({birth_info})</p>",
                        unsafe_allow_html=True
                    )

            with col3:
                # 操作按钮
                st.markdown("<p style='text-align:center; margin:0;'>&nbsp;</p>", unsafe_allow_html=True)

                # 编辑按钮
                if st.button("✏️ 编辑", key=f"edit_{kid['id']}", use_container_width=True):
                    st.session_state["edit_kid_id"] = kid["id"]
                    st.rerun()

                # 删除按钮
                if st.button("🗑️ 删除", key=f"del_{kid['id']}", use_container_width=True):
                    st.session_state["confirm_delete_kid_id"] = kid["id"]
                    st.session_state["confirm_delete_kid_name"] = kid["name"]
                    st.rerun()


def _show_kid_delete_confirm(db: DBManager):
    """
    显示删除确认对话框

    参数:
        db: 数据库管理器实例
    """
    confirm_id = st.session_state.get("confirm_delete_kid_id")
    if not confirm_id:
        return

    confirm_name = st.session_state.get("confirm_delete_kid_name", "")
    st.warning(f"⚠️ 确定要删除 {confirm_name} 的档案吗？此操作不可恢复！")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("✅ 确认删除", key="confirm_del", use_container_width=True, type="primary"):
            with st.spinner(LOADING_DELETE):
                db.delete_kid(confirm_id)
            # 如果删除的是当前选中的幼儿，清除选中状态
            if st.session_state.get("current_kid_id") == confirm_id:
                st.session_state.pop("current_kid_id", None)
                st.session_state.pop("current_kid_name", None)
            st.session_state.pop("confirm_delete_kid_id", None)
            st.session_state.pop("confirm_delete_kid_name", None)
            st.success(f"✅ 已删除 {confirm_name}")
            st.toast("🗑️ 删除完成，页面即将刷新...")
            st.rerun()
    with col2:
        if st.button("❌ 取消", key="cancel_del", use_container_width=True):
            st.session_state.pop("confirm_delete_kid_id", None)
            st.session_state.pop("confirm_delete_kid_name", None)
            st.rerun()


def _show_kid_form(db: DBManager, kids: list):
    """
    显示添加/编辑幼儿表单

    参数:
        db: 数据库管理器实例
        kids: 幼儿列表
    """
    st.divider()

    edit_id = st.session_state.get("edit_kid_id")

    if edit_id:
        st.subheader("✏️ 编辑幼儿信息")
        with st.spinner(LOADING_KID_INFO):
            kid_info = db.get_kid(edit_id)
        if not kid_info:
            st.error(ERR_KID_NOT_FOUND)
            st.session_state.pop("edit_kid_id", None)
            return
        default_name = kid_info["name"]
        default_nickname = kid_info.get("nickname", "")
        default_birth_year = kid_info.get("birth_year", datetime.now().year)
    else:
        st.subheader("➕ 添加新幼儿")
        default_name = ""
        default_nickname = ""
        default_birth_year = datetime.now().year

    # 检查是否达到最大数量
    if not edit_id and len(kids) >= MAX_KIDS_COUNT:
        st.warning(f"⚠️ 最多支持 {MAX_KIDS_COUNT} 个幼儿档案，已达到上限")
        st.info("💡 如需添加新幼儿，请先删除现有档案")
        return

    # 表单（含CSRF防护）
    with st.form("kid_form"):
        add_csrf_hidden_field()

        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input(
                FORM_KID_NAME,
                value=default_name,
                max_chars=20,
                help="请输入宝贝的姓名"
            )
        with col2:
            nickname = st.text_input(
                FORM_KID_NICKNAME,
                value=default_nickname,
                max_chars=20,
                help="给宝贝起个可爱的昵称"
            )

        birth_year = st.number_input(
            FORM_KID_BIRTH_YEAR,
            min_value=2015,
            max_value=datetime.now().year,
            value=default_birth_year,
            help="选择宝贝的出生年份，用于计算年龄"
        )

        avatar = st.file_uploader(
            FORM_KID_AVATAR,
            type=["png", "jpg", "jpeg"],
            help="上传宝贝的照片作为头像（可选）"
        )

        submitted = st.form_submit_button(f"💾 {BTN_SAVE}", use_container_width=True)

        if submitted:
            _handle_kid_form_submit(db, edit_id, name, nickname, birth_year, avatar)

    # 取消编辑按钮
    if edit_id and st.button("❌ 取消编辑", use_container_width=True):
        st.session_state.pop("edit_kid_id", None)
        st.rerun()


def _handle_kid_form_submit(db: DBManager, edit_id, name, nickname, birth_year, avatar):
    """
    处理幼儿表单提交

    参数:
        db: 数据库管理器实例
        edit_id: 编辑的幼儿ID（None表示新增）
        name: 姓名
        nickname: 昵称
        birth_year: 出生年份
        avatar: 头像文件
    """
    # CSRF验证
    if not verify_form_csrf():
        st.error("安全验证失败，请刷新页面后重试")
        return

    if not name.strip():
        st.error(MSG_NAME_REQUIRED)
        return

    # 保存头像（带进度提示）
    avatar_path = None
    if avatar:
        with st.spinner(LOADING_AVATAR):
            # 确保目录存在
            avatar_dir = db.db_path.parent.parent / "images"
            avatar_dir.mkdir(parents=True, exist_ok=True)
            # 使用safe_filename过滤上传文件名，防止路径遍历攻击
            safe_name = safe_filename(avatar.name)
            avatar_path = str(avatar_dir / f"avatar_{datetime.now().strftime('%Y%m%d%H%M%S')}_{safe_name}")
            with open(avatar_path, "wb") as f:
                f.write(avatar.getvalue())

    data = {
        "name": name.strip(),
        "nickname": nickname.strip() if nickname else None,
        "birth_year": int(birth_year),
    }
    if avatar_path:
        data["avatar"] = avatar_path

    if edit_id:
        with st.spinner(LOADING_SAVE):
            db.update_kid(edit_id, data)
        st.success(MSG_UPDATE_SUCCESS)
        st.session_state.pop("edit_kid_id", None)
    else:
        with st.spinner(LOADING_ADDING):
            new_id = db.add_kid(**data)
        st.success(MSG_ADD_SUCCESS)
        # 自动选中新添加的幼儿
        st.session_state["current_kid_id"] = new_id
        st.session_state["current_kid_name"] = data["name"]
        st.balloons()

    # 刷新CSRF token
    refresh_csrf_token()
    st.toast("🎉 操作完成！")
    st.rerun()
