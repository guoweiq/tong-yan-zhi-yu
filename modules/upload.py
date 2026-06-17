"""
自定义上传模块
管理家长上传的自定义内容
支持单文件和批量上传

v1.6.0 - 集成常量和CSRF防护
"""

import streamlit as st
from datetime import datetime
from pathlib import Path

from database.db_manager import DBManager
from config import SUPPORTED_AUDIO_TYPES, SUPPORTED_IMAGE_TYPES, FILE_SIZE_LIMIT
from utils.helpers import validate_file_type, check_file_size, safe_filename
from utils.logger import log_info, log_error
from utils.csrf import add_csrf_hidden_field, verify_form_csrf, refresh_csrf_token
from constants import (
    PAGE_UPLOAD, DESC_UPLOAD,
    MSG_UPLOAD_SUCCESS, MSG_DELETE_SUCCESS, MSG_CONTENT_NAME_REQUIRED,
    MSG_FILE_REQUIRED, ERR_FILE_TYPE_INVALID, ERR_FILE_TOO_LARGE,
    BTN_UPLOAD, BTN_REFRESH,
    FORM_UPLOAD_NAME, FORM_UPLOAD_CATEGORY, FORM_UPLOAD_FILE,
    LOADING_KIDS, LOADING_DB,
    TIP_NO_UPLOADS,
)


def show_upload_manager():
    """
    显示自定义上传管理界面
    """
    st.header(PAGE_UPLOAD)
    st.caption(DESC_UPLOAD)

    db = DBManager()

    # 选择幼儿（可选）
    with st.spinner(LOADING_KIDS):
        kids = db.get_all_kids()
    kid_options = {0: "👤 不关联幼儿"}
    if kids:
        kid_options.update({k["id"]: f"👶 {k['name']}" for k in kids})

    selected_kid_id = st.selectbox(
        "👶 关联幼儿（可选）",
        options=list(kid_options.keys()),
        format_func=lambda x: kid_options[x],
    )

    # 上传文件
    st.divider()

    # 上传模式切换
    upload_mode = st.radio(
        "📂 上传模式",
        ["📄 单文件上传", "📦 批量上传"],
        horizontal=True,
        label_visibility="visible",
    )

    st.subheader("➕ 上传新内容")

    if upload_mode == "📄 单文件上传":
        _show_single_upload(db, selected_kid_id)
    else:
        _show_batch_upload(db, selected_kid_id)

    # 显示已上传内容
    st.divider()
    st.subheader("📂 已上传内容")

    with st.spinner(LOADING_DB):
        contents = db.get_custom_contents()

    if not contents:
        st.info(TIP_NO_UPLOADS)
        return

    for content in contents:
        type_icon = "🎵" if content["file_type"] == "audio" else "🖼️"

        with st.container(border=True):
            col1, col2 = st.columns([3, 1])

            with col1:
                st.markdown(f"<h4 style='color:#FF6B6B; margin:0;'>{type_icon} {content['name']}</h4>", unsafe_allow_html=True)
                st.markdown(f"<p style='font-size:16px;'>📁 类型: {content['file_type']}</p>", unsafe_allow_html=True)
                if content.get("category"):
                    st.markdown(f"<p style='font-size:16px;'>🏷️ 分类: {content['category']}</p>", unsafe_allow_html=True)
                st.markdown(f"<p style='font-size:14px; color:#888;'>📅 上传时间: {content['created_at']}</p>", unsafe_allow_html=True)

            with col2:
                # 预览
                if content["file_type"] == "audio" and Path(content["file_path"]).exists():
                    with open(content["file_path"], "rb") as f:
                        st.audio(f.read(), format="audio/mp3")
                elif content["file_type"] == "image" and Path(content["file_path"]).exists():
                    st.image(content["file_path"], width=120)
                else:
                    st.markdown(f"<p style='text-align:center; font-size:50px;'>{type_icon}</p>", unsafe_allow_html=True)

                if st.button("🗑️ 删除", key=f"del_upload_{content['id']}", use_container_width=True):
                    with st.spinner("🗑️ 正在删除..."):
                        # 删除文件
                        try:
                            Path(content["file_path"]).unlink(missing_ok=True)
                        except Exception:
                            pass
                        # 删除数据库记录
                        db.delete_custom_content(content["id"])
                    st.success(MSG_DELETE_SUCCESS)
                    st.toast("🗑️ 删除完成！")
                    st.rerun()


def _show_single_upload(db: DBManager, selected_kid_id: int):
    """
    显示单文件上传界面

    参数:
        db: 数据库管理器实例
        selected_kid_id: 选中的幼儿ID
    """
    with st.form("upload_form"):
        add_csrf_hidden_field()

        col1, col2 = st.columns(2)
        with col1:
            content_name = st.text_input(FORM_UPLOAD_NAME, max_chars=50, placeholder="如: 宝贝的第一首歌")
        with col2:
            category = st.text_input(FORM_UPLOAD_CATEGORY, placeholder="如: 自定义儿歌, 家庭录音")

        uploaded_file = st.file_uploader(
            FORM_UPLOAD_FILE,
            type=["mp3", "wav", "ogg", "png", "jpg", "jpeg"],
        )

        submitted = st.form_submit_button(f"📤 {BTN_UPLOAD}")

        if submitted:
            if not verify_form_csrf():
                st.error("安全验证失败，请刷新页面后重试")
                return

            if not content_name.strip():
                st.error(MSG_CONTENT_NAME_REQUIRED)
                return

            if not uploaded_file:
                st.error(MSG_FILE_REQUIRED)
                return

            # 处理单个文件上传（带进度条）
            progress_bar, progress_text = _show_upload_progress()
            result = _process_single_file(
                uploaded_file, content_name.strip(), category.strip(),
                selected_kid_id, db, progress_bar, progress_text
            )
            if result:
                st.success(f"✅ {result} {MSG_UPLOAD_SUCCESS}")
                st.balloons()
                st.toast("🎉 文件上传完成！")
                refresh_csrf_token()
                st.rerun()


def _show_upload_progress():
    """
    显示上传进度条

    返回:
        progress_bar, progress_text
    """
    progress_text = st.empty()
    progress_bar = st.progress(0, text="📦 准备上传...")
    return progress_bar, progress_text


def _show_single_upload_progress(uploaded_file, progress_bar, progress_text):
    """
    更新单文件上传进度
    """
    progress_bar.progress(0.3, text="📦 正在验证文件...")
    progress_text.markdown(
        f"<p style='color:#4ECDC4; font-size:16px;'>⏳ 验证文件: <strong>{uploaded_file.name}</strong></p>",
        unsafe_allow_html=True
    )


def _show_single_save_progress(progress_bar, progress_text):
    """
    更新保存进度
    """
    progress_bar.progress(0.7, text="💾 正在保存到数据库...")
    progress_text.markdown(
        f"<p style='color:#4ECDC4; font-size:16px;'>⏳ 保存数据中...</p>",
        unsafe_allow_html=True
    )


def _finish_upload_progress(progress_bar, progress_text):
    """
    完成上传进度
    """
    progress_bar.progress(1.0, text="✅ 上传完成！")
    progress_text.markdown(
        f"<p style='color:#4ECDC4; font-size:16px;'>✅ 上传成功！</p>",
        unsafe_allow_html=True
    )


def _process_single_file(uploaded_file, content_name: str, category: str,
                         selected_kid_id: int, db: DBManager,
                         progress_bar=None, progress_text=None) -> str:
    """
    处理单个文件上传

    返回:
        成功返回类型图标，失败返回None
    """
    if progress_bar and progress_text:
        _show_single_upload_progress(uploaded_file, progress_bar, progress_text)

    # 对上传文件名进行安全过滤，防止路径遍历攻击
    safe_file_name = safe_filename(uploaded_file.name)
    file_ext = Path(safe_file_name).suffix.lower()
    if file_ext in SUPPORTED_AUDIO_TYPES:
        file_type = "audio"
        size_limit_key = "mp3"
        save_dir = Path("assets/audio/uploads")
        type_icon = "🎵"
    elif file_ext in SUPPORTED_IMAGE_TYPES:
        file_type = "image"
        size_limit_key = "image"
        save_dir = Path("assets/images/uploads")
        type_icon = "🖼️"
    else:
        st.error(f"❌ {ERR_FILE_TYPE_INVALID}: {uploaded_file.name}")
        return None

    # 检查文件大小
    file_size = len(uploaded_file.getvalue())
    if file_size > FILE_SIZE_LIMIT[size_limit_key]:
        st.error(f"❌ {ERR_FILE_TOO_LARGE}: {FILE_SIZE_LIMIT[size_limit_key] / 1024 / 1024:.1f}MB")
        return None

    # 保存文件
    save_dir.mkdir(parents=True, exist_ok=True)
    safe_name = safe_filename(content_name)
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    file_path = save_dir / f"{safe_name}_{timestamp}{file_ext}"

    with open(file_path, "wb") as f:
        f.write(uploaded_file.getvalue())

    if progress_bar and progress_text:
        _show_single_save_progress(progress_bar, progress_text)

    # 记录文件上传日志
    file_size_mb = file_size / (1024 * 1024)
    log_info(
        f"文件上传成功 - 名称: {uploaded_file.name}, 大小: {file_size_mb:.2f}MB, 类型: {file_type}",
        module="upload"
    )

    # 添加到数据库
    kid_id = selected_kid_id if selected_kid_id > 0 else None
    db.add_custom_content(
        name=content_name,
        file_type=file_type,
        file_path=str(file_path),
        kid_id=kid_id,
        category=category if category else None,
    )

    if progress_bar and progress_text:
        _finish_upload_progress(progress_bar, progress_text)

    return type_icon


def _show_batch_upload(db: DBManager, selected_kid_id: int):
    """
    显示批量上传界面

    参数:
        db: 数据库管理器实例
        selected_kid_id: 选中的幼儿ID
    """
    st.markdown("<p style='color:#4ECDC4; font-size:16px;'>💡 提示：可以一次选择多个文件进行批量上传，所有文件将使用相同的分类设置</p>", unsafe_allow_html=True)

    # 统一选择分类和标签
    col1, col2 = st.columns(2)
    with col1:
        batch_category = st.text_input(
            "🏷️ 统一分类",
            placeholder="如: 自定义儿歌, 家庭录音",
            key="batch_category",
        )
    with col2:
        batch_tag = st.text_input(
            "📌 统一标签",
            placeholder="如: 宝宝最爱, 中文学习",
            key="batch_tag",
        )

    # 批量文件选择（支持多文件）
    uploaded_files = st.file_uploader(
        "📁 选择多个文件（按住 Ctrl/Cmd 可多选）",
        type=["mp3", "wav", "ogg", "png", "jpg", "jpeg"],
        accept_multiple_files=True,
        key="batch_file_uploader",
    )

    if uploaded_files:
        # 显示待上传文件列表
        st.markdown(f"### 📋 待上传文件列表（共 {len(uploaded_files)} 个）")

        # 文件预览表格
        for idx, f in enumerate(uploaded_files):
            file_ext = Path(f.name).suffix.lower()
            if file_ext in SUPPORTED_AUDIO_TYPES:
                icon = "🎵"
                ftype = "音频"
            elif file_ext in SUPPORTED_IMAGE_TYPES:
                icon = "🖼️"
                ftype = "图片"
            else:
                icon = "📄"
                ftype = "未知"
            file_size_mb = len(f.getvalue()) / 1024 / 1024
            st.markdown(
                f"<p style='font-size:16px; margin:4px 0;'>"
                f"{icon} <strong>{f.name}</strong> — {ftype} ({file_size_mb:.2f}MB)</p>",
                unsafe_allow_html=True,
            )

        st.divider()

        # 开始批量上传按钮
        if st.button("🚀 开始批量上传", type="primary", use_container_width=True):
            _process_batch_upload(
                uploaded_files, batch_category.strip(), batch_tag.strip(),
                selected_kid_id, db
            )
    else:
        st.info("📁 请选择要上传的文件（支持多选）")


def _process_batch_upload(uploaded_files, category: str, tag: str,
                          selected_kid_id: int, db: DBManager):
    """
    处理批量文件上传

    参数:
        uploaded_files: 上传的文件列表
        category: 统一分类
        tag: 统一标签
        selected_kid_id: 选中的幼儿ID
        db: 数据库管理器实例
    """
    total_files = len(uploaded_files)
    success_count = 0
    fail_count = 0
    failed_files = []  # 记录失败的文件信息

    # 进度显示容器
    progress_container = st.container()
    result_container = st.container()

    with progress_container:
        # 创建进度条
        progress_bar = st.progress(0, text="📦 准备上传...")
        status_text = st.empty()

        for idx, uploaded_file in enumerate(uploaded_files):
            # 更新进度
            progress = (idx) / total_files
            progress_bar.progress(progress, text=f"📦 正在上传 {idx + 1}/{total_files} 个文件...")
            status_text.markdown(
                f"<p style='color:#4ECDC4; font-size:16px;'>"
                f"⏳ 正在处理: <strong>{uploaded_file.name}</strong> ({idx + 1}/{total_files})</p>",
                unsafe_allow_html=True,
            )

            try:
                # 对上传文件名进行安全过滤
                safe_file_name = safe_filename(uploaded_file.name)
                file_ext = Path(safe_file_name).suffix.lower()

                # 判断文件类型
                if file_ext in SUPPORTED_AUDIO_TYPES:
                    file_type = "audio"
                    size_limit_key = "mp3"
                    save_dir = Path("assets/audio/uploads")
                elif file_ext in SUPPORTED_IMAGE_TYPES:
                    file_type = "image"
                    size_limit_key = "image"
                    save_dir = Path("assets/images/uploads")
                else:
                    fail_count += 1
                    failed_files.append({
                        "name": uploaded_file.name,
                        "error": ERR_FILE_TYPE_INVALID,
                    })
                    continue

                # 检查文件大小
                file_size = len(uploaded_file.getvalue())
                if file_size > FILE_SIZE_LIMIT[size_limit_key]:
                    fail_count += 1
                    failed_files.append({
                        "name": uploaded_file.name,
                        "error": f"{ERR_FILE_TOO_LARGE} ({FILE_SIZE_LIMIT[size_limit_key] / 1024 / 1024:.1f}MB)",
                    })
                    continue

                # 保存文件
                save_dir.mkdir(parents=True, exist_ok=True)
                content_name = Path(safe_file_name).stem
                safe_name = safe_filename(content_name)
                timestamp = datetime.now().strftime("%Y%m%d%H%M%S%f")
                file_path = save_dir / f"{safe_name}_{timestamp}{file_ext}"

                with open(file_path, "wb") as f:
                    f.write(uploaded_file.getvalue())

                # 添加到数据库
                kid_id = selected_kid_id if selected_kid_id > 0 else None
                file_category = category if category else ("自定义音频" if file_type == "audio" else "自定义图片")
                if tag:
                    file_category = f"{file_category},{tag}"

                db.add_custom_content(
                    name=content_name,
                    file_type=file_type,
                    file_path=str(file_path),
                    kid_id=kid_id,
                    category=file_category,
                )

                success_count += 1

            except Exception as e:
                fail_count += 1
                failed_files.append({
                    "name": uploaded_file.name,
                    "error": str(e),
                })
                continue

        # 更新进度到100%
        progress_bar.progress(1.0, text="✅ 上传完成！")

    # 显示上传结果汇总
    with result_container:
        st.divider()
        st.markdown("### 📊 上传结果汇总")

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("📁 总文件数", total_files)
        with col2:
            st.metric("✅ 成功", success_count)
        with col3:
            st.metric("❌ 失败", fail_count)

        if fail_count == 0:
            st.success(f"🎉 太棒了！全部 {success_count} 个文件上传成功！")
            st.balloons()
        elif success_count > 0:
            st.warning(f"⚠️ 成功上传 {success_count} 个文件，{fail_count} 个文件上传失败")
            with st.expander("❌ 查看失败文件详情"):
                for fail_info in failed_files:
                    st.markdown(
                        f"<p style='font-size:16px; color:#FF6B6B;'>"
                        f"❌ <strong>{fail_info['name']}</strong>: {fail_info['error']}</p>",
                        unsafe_allow_html=True,
                    )
        else:
            st.error(f"😞 很遗憾，{fail_count} 个文件全部上传失败")
            with st.expander("❌ 查看失败文件详情"):
                for fail_info in failed_files:
                    st.markdown(
                        f"<p style='font-size:16px; color:#FF6B6B;'>"
                        f"❌ <strong>{fail_info['name']}</strong>: {fail_info['error']}</p>",
                        unsafe_allow_html=True,
                    )

        if success_count > 0:
            st.toast("🎉 批量上传完成！")
            if st.button(f"🔄 {BTN_REFRESH}", use_container_width=True):
                st.rerun()
