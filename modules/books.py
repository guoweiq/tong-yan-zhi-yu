"""
有声绘本模块
管理绘本的网格展示、阅读模式、分页显示和中英文文本
使用温馨卡通风格UI，适合幼儿阅读
"""

import streamlit as st
from pathlib import Path

from database.db_manager import DBManager
from config import CONTENT_CATEGORIES, CATEGORY_COLORS, CATEGORY_ICONS


# ==================== 模块级常量 ====================
# 绘本分类颜色映射
_BOOK_COLORS = {
    "童话故事": "#FF6B6B",
    "科普绘本": "#4ECDC4",
    "国学经典": "#FF9F43",
    "英文绘本": "#9B59B6",
}

_BOOK_ICONS = {
    "童话故事": "📖",
    "科普绘本": "🔬",
    "国学经典": "📜",
    "英文绘本": "🇬🇧",
}


def show_books_library():
    """
    显示有声绘本馆主界面
    包含：分类筛选、绘本网格展示、阅读模式入口
    """
    # 检查是否处于阅读模式
    current_book_id = st.session_state.get("current_book")
    current_page = st.session_state.get("current_page", 1)
    
    if current_book_id:
        show_book_reader(current_book_id, current_page)
        return
    
    # 页面标题
    st.header("📚 有声绘本")
    st.caption("📖 精选绘本故事，开启阅读之旅")
    
    db = DBManager()
    
    # 检查当前幼儿
    current_kid_id = st.session_state.get("current_kid_id")
    if current_kid_id:
        kid = db.get_kid(current_kid_id)
        if kid:
            st.info(f"🎯 当前为 **{kid['name']}** 展示内容")
    
    # ==================== 分类筛选 ====================
    categories = ["全部"] + CONTENT_CATEGORIES.get("books", [])
    
    st.subheader("📂 选择分类")
    cols = st.columns(len(categories))
    
    for idx, cat in enumerate(categories):
        with cols[idx]:
            color = _BOOK_COLORS.get(cat, "#FF6B6B")
            icon = _BOOK_ICONS.get(cat, "📚")
            if cat == "全部":
                color = "#FF6B6B"
                icon = "🌈"
            
            btn_label = f"{icon} {cat}"
            if st.button(btn_label, key=f"book_cat_{cat}", use_container_width=True):
                st.session_state["book_category"] = cat
                st.rerun()
    
    selected_category = st.session_state.get("book_category", "全部")
    
    st.markdown(
        f"<p style='font-size:20px; color:#FF6B6B; font-weight:bold;'>📂 当前分类: {selected_category}</p>",
        unsafe_allow_html=True
    )
    
    # ==================== 获取绘本列表 ====================
    if selected_category == "全部":
        books = db.get_books()
    else:
        books = db.get_books(category=selected_category)
    
    if not books:
        st.info("📚 该分类下暂无绘本，试试其他分类吧！")
        return
    
    st.divider()
    
    # ==================== 绘本封面网格展示 ====================
    st.subheader(f"📚 共 {len(books)} 本绘本")
    
    cols = st.columns(3)
    for idx, book in enumerate(books):
        with cols[idx % 3]:
            color = _BOOK_COLORS.get(book.get("category", ""), "#FF6B6B")
            icon = _BOOK_ICONS.get(book.get("category", ""), "📖")
            
            with st.container(border=True):
                # 绘本封面图标（大图标作为占位）
                st.markdown(
                    f"""
                    <div style="text-align:center; padding:16px; background-color:{color}11; border-radius:16px;">
                        <p style='font-size:80px; margin:0;'>{icon}</p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                
                # 绘本标题
                st.markdown(
                    f"<h4 style='color:{color}; text-align:center; margin:12px 0 4px 0;'>{book['title']}</h4>",
                    unsafe_allow_html=True
                )
                
                # 英文标题
                if book.get("title_en"):
                    st.markdown(
                        f"<p style='color:#888; font-size:14px; text-align:center; margin:0;'>🇬🇧 {book['title_en']}</p>",
                        unsafe_allow_html=True
                    )
                
                # 页数和分类信息
                col_info1, col_info2 = st.columns(2)
                with col_info1:
                    st.markdown(
                        f"<p style='text-align:center; font-size:16px; margin:4px 0;'>📄 {book.get('pages', 0)} 页</p>",
                        unsafe_allow_html=True
                    )
                with col_info2:
                    if book.get("category"):
                        st.markdown(
                            f"""
                            <p style='text-align:center; font-size:14px; margin:4px 0;'>
                                <span style='background-color:{color}22; color:{color}; padding:2px 8px; border-radius:12px;'>
                                    🏷️ {book['category']}
                                </span>
                            </p>
                            """,
                            unsafe_allow_html=True
                        )
                
                # 开始阅读按钮（大按钮）
                if st.button(
                    "📖 开始阅读",
                    key=f"read_book_{book['id']}",
                    use_container_width=True,
                    type="primary"
                ):
                    st.session_state["current_book"] = book["id"]
                    st.session_state["current_page"] = 1
                    # 记录阅读开始到学习日志
                    if current_kid_id:
                        db.add_learning_log(
                            kid_id=current_kid_id,
                            content_type="books",
                            content_id=book["id"],
                            event_type="播放开始"
                        )
                    st.rerun()


def show_book_reader(book_id: int, page_num: int = 1):
    """
    显示绘本阅读器
    包含：分页显示、中英文文本、图片占位、翻页控制
    
    参数:
        book_id: 绘本ID
        page_num: 当前页码
    """
    db = DBManager()
    book = db.get_book(book_id)
    
    if not book:
        st.error("😢 绘本不存在")
        st.session_state.pop("current_book", None)
        st.session_state.pop("current_page", None)
        return
    
    pages = db.get_book_pages(book_id)
    
    if not pages:
        st.info("📚 该绘本暂无内容")
        if st.button("📚 返回绘本列表", use_container_width=True):
            st.session_state.pop("current_book", None)
            st.session_state.pop("current_page", None)
            st.rerun()
        return
    
    # 页面标题
    st.header(f"📚 {book['title']}")
    if book.get("title_en"):
        st.caption(f"🇬🇧 {book['title_en']}")
    
    # ==================== 查找当前页面 ====================
    current_page = None
    for p in pages:
        if p["page_num"] == page_num:
            current_page = p
            break
    
    if not current_page:
        st.error("😢 页面不存在")
        return
    
    # ==================== 页面内容展示 - 大卡片式布局 ====================
    with st.container(border=True):
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # 图片占位区域
            if current_page.get("image_path") and Path(current_page["image_path"]).exists():
                st.image(current_page["image_path"], use_column_width=True)
            else:
                # 图片占位
                st.markdown(
                    f"""
                    <div style="text-align:center; padding:40px; background-color:rgba(255,248,220,0.5); 
                                border-radius:20px; min-height:300px; display:flex; align-items:center; justify-content:center;">
                        <div>
                            <p style='font-size:120px; margin:0;'>🎨</p>
                            <p style='color:#888; font-size:18px; margin:8px 0;'>🖼️ 图片占位</p>
                            <p style='color:#aaa; font-size:14px; margin:0;'>绘本插图将显示在这里</p>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
        
        with col2:
            # 中文文本
            if current_page.get("text_cn"):
                st.markdown(
                    f"""
                    <div style="background-color:rgba(255,107,107,0.1); padding:16px; border-radius:16px; margin-bottom:12px;">
                        <h3 style='color:#FF6B6B; margin:0 0 8px 0; font-size:22px;'>🇨🇳 中文</h3>
                        <p style='font-size:20px; line-height:1.8; margin:0;'>{current_page['text_cn']}</p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            
            # 英文文本
            if current_page.get("text_en"):
                st.markdown(
                    f"""
                    <div style="background-color:rgba(78,205,196,0.1); padding:16px; border-radius:16px; margin-bottom:12px;">
                        <h3 style='color:#4ECDC4; margin:0 0 8px 0; font-size:22px;'>🇬🇧 English</h3>
                        <p style='font-size:18px; line-height:1.8; margin:0; font-style:italic;'>{current_page['text_en']}</p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            
            # 音频播放
            if current_page.get("audio_path") and Path(current_page["audio_path"]).exists():
                with open(current_page["audio_path"], "rb") as f:
                    audio_bytes = f.read()
                st.audio(audio_bytes, format="audio/mp3")
            else:
                st.markdown(
                    "<div style='text-align:center; padding:12px; background-color:rgba(255,248,220,0.5); border-radius:16px;'>"
                    "<p style='font-size:30px; margin:0;'>🔊</p>"
                    "<p style='color:#888; font-size:14px; margin:0;'>🎵 暂无音频</p>"
                    "</div>",
                    unsafe_allow_html=True
                )
    
    # ==================== 翻页控制 - 大按钮设计 ====================
    st.divider()
    
    total_pages = len(pages)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col1:
        # 上一页按钮
        if page_num > 1:
            if st.button(
                "⬅️ 上一页",
                use_container_width=True,
                type="secondary"
            ):
                st.session_state["current_page"] = page_num - 1
                st.rerun()
        else:
            st.markdown(
                "<div style='text-align:center; padding:12px; background-color:#f0f0f0; border-radius:16px;'>"
                "<p style='color:#ccc; font-size:18px; margin:0;'>⬅️ 上一页</p>"
                "</div>",
                unsafe_allow_html=True
            )
    
    with col2:
        # 页码显示和进度条
        st.markdown(
            f"<h3 style='text-align:center; color:#FF6B6B; margin:0;'>📄 第 {page_num} / {total_pages} 页</h3>",
            unsafe_allow_html=True
        )
        # 进度条
        progress = page_num / total_pages
        st.progress(progress, text=f"阅读进度: {int(progress * 100)}%")
    
    with col3:
        # 下一页按钮
        if page_num < total_pages:
            if st.button(
                "下一页 ➡️",
                use_container_width=True,
                type="secondary"
            ):
                st.session_state["current_page"] = page_num + 1
                st.rerun()
        else:
            st.markdown(
                "<div style='text-align:center; padding:12px; background-color:#f0f0f0; border-radius:16px;'>"
                "<p style='color:#ccc; font-size:18px; margin:0;'>下一页 ➡️</p>"
                "</div>",
                unsafe_allow_html=True
            )
    
    # ==================== 底部操作栏 ====================
    st.divider()
    
    col1, col2 = st.columns(2)
    with col1:
        # 返回绘本列表
        if st.button("📚 返回绘本列表", use_container_width=True):
            st.session_state.pop("current_book", None)
            st.session_state.pop("current_page", None)
            st.rerun()
    
    with col2:
        # 快速跳转
        jump_page = st.number_input(
            "快速跳转",
            min_value=1,
            max_value=total_pages,
            value=page_num,
            key="jump_page"
        )
        if st.button("🚀 跳转", use_container_width=True):
            st.session_state["current_page"] = int(jump_page)
            st.rerun()
