"""
家长备注模块
管理家长对幼儿的观察记录和备注

v1.6.0 - 集成常量和CSRF防护
"""

import streamlit as st
from datetime import datetime

from database.db_manager import DBManager
from utils.csrf import add_csrf_hidden_field, verify_form_csrf, refresh_csrf_token
from constants import (
    PAGE_NOTES, DESC_NOTES,
    MSG_SAVE_SUCCESS, MSG_DELETE_SUCCESS, MSG_NOTE_REQUIRED,
    BTN_SAVE,
    FORM_NOTE_DATE, FORM_NOTE_TAGS, FORM_NOTE_CONTENT, FORM_NOTE_PHOTO,
    TIP_ADD_KID_FIRST, TIP_NO_NOTES,
)


def show_parent_notes():
    """
    显示家长备注界面
    """
    st.header(PAGE_NOTES)
    st.caption(DESC_NOTES)

    db = DBManager()

    # 选择幼儿
    kids = db.get_all_kids()
    if not kids:
        st.warning(TIP_ADD_KID_FIRST)
        return

    kid_names = {k["id"]: k["name"] for k in kids}
    selected_kid_id = st.selectbox(
        "👶 选择幼儿",
        options=list(kid_names.keys()),
        format_func=lambda x: kid_names[x],
    )

    # 添加新备注
    st.divider()
    st.subheader("➕ 添加新备注")

    with st.form("note_form"):
        add_csrf_hidden_field()

        col1, col2 = st.columns(2)
        with col1:
            note_date = st.date_input(FORM_NOTE_DATE, value=datetime.now())
        with col2:
            tags = st.text_input(FORM_NOTE_TAGS, placeholder="如: 语言发展, 社交能力")

        note_text = st.text_area(FORM_NOTE_CONTENT, height=150, max_chars=1000, placeholder="记录宝贝今天的精彩表现...")
        photo = st.file_uploader(FORM_NOTE_PHOTO, type=["png", "jpg", "jpeg"])

        submitted = st.form_submit_button(f"💾 {BTN_SAVE}备注")

        if submitted:
            # CSRF验证
            if not verify_form_csrf():
                st.error("安全验证失败，请刷新页面后重试")
                return

            if not note_text.strip():
                st.error(MSG_NOTE_REQUIRED)
                return

            photo_path = None
            if photo:
                photo_path = f"assets/images/note_{datetime.now().strftime('%Y%m%d%H%M%S')}.png"
                with open(photo_path, "wb") as f:
                    f.write(photo.getvalue())

            db.add_observation(
                kid_id=selected_kid_id,
                observation_date=note_date.strftime("%Y-%m-%d"),
                note_text=note_text.strip(),
                tags=tags.strip() if tags else None,
                photo_path=photo_path,
            )
            st.success(MSG_SAVE_SUCCESS)
            st.balloons()
            refresh_csrf_token()
            st.rerun()

    # 显示历史备注
    st.divider()
    st.subheader("📋 历史备注")

    observations = db.get_observations(kid_id=selected_kid_id)

    if not observations:
        st.info(TIP_NO_NOTES)
        return

    for obs in observations:
        with st.container(border=True):
            col1, col2 = st.columns([4, 1])

            with col1:
                st.markdown(f"<h4 style='color:#FF6B6B; margin:0;'>📅 {obs['observation_date']}</h4>", unsafe_allow_html=True)
                st.markdown(f"<p style='font-size:18px; line-height:1.8;'>{obs['note_text']}</p>", unsafe_allow_html=True)

                if obs.get("tags"):
                    tags_list = [t.strip() for t in obs["tags"].split(",")]
                    tags_html = " ".join([f"<span style='background-color:#FFE4E1; color:#FF6B6B; padding:2px 10px; border-radius:12px; font-size:14px;'>🏷️ {t}</span>" for t in tags_list])
                    st.markdown(f"<p style='margin-top:8px;'>{tags_html}</p>", unsafe_allow_html=True)

            with col2:
                if obs.get("photo_path"):
                    st.image(obs["photo_path"], width=120)
                else:
                    st.markdown("<p style='text-align:center; font-size:50px;'>📝</p>", unsafe_allow_html=True)

                if st.button("🗑️ 删除", key=f"del_obs_{obs['id']}", use_container_width=True):
                    db.delete_observation(obs["id"])
                    st.success(MSG_DELETE_SUCCESS)
                    st.rerun()
