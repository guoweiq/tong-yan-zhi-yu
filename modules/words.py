"""
单词卡模块
管理单词卡的学习和展示
包含：主题分类、卡片式布局、音频播放、家长控制显示模式
使用温馨卡通风格UI，适合幼儿学习
"""

import streamlit as st
from pathlib import Path

from database.db_manager import DBManager
from config import CONTENT_CATEGORIES, CATEGORY_COLORS, CATEGORY_ICONS


# ==================== 模块级常量 ====================
# 单词分类颜色映射（局部缓存）
_WORD_COLORS = {
    "动物": "#FF6B6B",
    "水果": "#4ECDC4",
    "颜色": "#9B59B6",
    "数字": "#FF9F43",
    "交通工具": "#3498DB",
    "日常用品": "#2ECC71",
    "家庭": "#E74C3C",
}

_WORD_ICONS = {
    "动物": "🐾",
    "水果": "🍎",
    "颜色": "🎨",
    "数字": "🔢",
    "交通工具": "🚗",
    "日常用品": "🏠",
    "家庭": "👨‍👩‍👧‍👦",
}


def show_words_library():
    """
    显示单词卡主界面
    包含：主题分类筛选、卡片式布局、音频播放、家长控制模式
    """
    # 页面标题
    st.header("🔤 单词卡")
    st.caption("🌟 图文结合的词汇学习，轻松认识世界")
    
    db = DBManager()
    
    # 检查当前幼儿
    current_kid_id = st.session_state.get("current_kid_id")
    if current_kid_id:
        kid = db.get_kid(current_kid_id)
        if kid:
            st.info(f"🎯 当前为 **{kid['name']}** 展示内容")
    
    # ==================== v1.5 家长控制：文字显示开关 ====================
    st.subheader("👨‍👩‍👧‍👦 家长设置")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        st.caption("💡 家长可关闭文字显示，让幼儿仅通过图片和声音学习")
    with col2:
        # 文字显示开关（默认开启）
        show_text = st.toggle(
            "显示文字",
            value=st.session_state.get("words_show_text", True),
            key="words_show_text_toggle",
            help="关闭后只显示图片，隐藏中文和英文文字"
        )
        st.session_state["words_show_text"] = show_text
    
    if not show_text:
        st.success("🎮 已开启「仅看图听音」模式，适合培养幼儿的图像识别能力")
    
    st.divider()
    
    # ==================== 主题分类筛选 ====================
    categories = ["全部"] + CONTENT_CATEGORIES.get("words", [])
    
    st.subheader("📂 选择主题")
    cols = st.columns(min(len(categories), 6))
    
    for idx, cat in enumerate(categories):
        with cols[idx]:
            icon = _WORD_ICONS.get(cat, "🔤")
            color = _WORD_COLORS.get(cat, "#FF6B6B")
            if cat == "全部":
                icon = "🌈"
                color = "#FF6B6B"
            
            btn_label = f"{icon} {cat}"
            if st.button(btn_label, key=f"word_cat_{cat}", use_container_width=True):
                st.session_state["word_category"] = cat
                st.rerun()
    
    selected_category = st.session_state.get("word_category", "全部")
    
    st.markdown(
        f"<p style='font-size:20px; color:#FF6B6B; font-weight:bold;'>📂 当前主题: {selected_category}</p>",
        unsafe_allow_html=True
    )
    
    # ==================== 获取单词列表 ====================
    if selected_category == "全部":
        words = db.get_words()
    else:
        words = db.get_words(category=selected_category)
    
    if not words:
        st.info("🔤 该主题下暂无单词卡，试试其他主题吧！")
        return
    
    st.divider()
    
    # ==================== 显示统计 ====================
    st.markdown(
        f"<p style='font-size:18px;'>📊 共找到 <b>{len(words)}</b> 个单词</p>",
        unsafe_allow_html=True
    )
    
    # ==================== 卡片式布局 - 大图+中文+英文 ====================
    cols = st.columns(4)
    for idx, word in enumerate(words):
        with cols[idx % 4]:
            color = _WORD_COLORS.get(word.get("category", ""), "#FF6B6B")
            icon = _WORD_ICONS.get(word.get("category", ""), "🔤")
            
            with st.container(border=True):
                # 分类标签
                st.markdown(
                    f"""
                    <p style='text-align:center; margin:0 0 8px 0;'>
                        <span style='background-color:{color}22; color:{color}; padding:2px 10px; 
                                    border-radius:12px; font-size:12px; font-weight:bold;'>
                            🏷️ {word.get('category', '其他')}
                        </span>
                    </p>
                    """,
                    unsafe_allow_html=True
                )
                
                # 显示图片或图标（大图）
                if word.get("image_path") and Path(word["image_path"]).exists():
                    st.image(word["image_path"], use_column_width=True)
                else:
                    # 大图标占位
                    st.markdown(
                        f"""
                        <div style="text-align:center; padding:16px; background-color:{color}11; border-radius:16px;">
                            <p style='font-size:60px; margin:0;'>{icon}</p>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                
                # 根据家长设置决定是否显示文字
                if show_text:
                    # 中文词（大字体）
                    st.markdown(
                        f"<h3 style='text-align:center; color:{color}; margin:8px 0 4px 0;'>{word['word']}</h3>",
                        unsafe_allow_html=True
                    )
                    
                    # 英文词
                    if word.get("word_en"):
                        st.markdown(
                            f"<p style='text-align:center; color:#4ECDC4; font-size:18px; font-weight:bold; margin:4px 0;'>"
                            f"🇬🇧 {word['word_en']}</p>",
                            unsafe_allow_html=True
                        )
                else:
                    # 仅看图听音模式下，显示一个小提示
                    st.markdown(
                        "<p style='text-align:center; color:#ccc; font-size:12px; margin:4px 0;'>👆 点击播放听发音</p>",
                        unsafe_allow_html=True
                    )
                
                # 音频播放
                if word.get("audio_path") and Path(word["audio_path"]).exists():
                    with open(word["audio_path"], "rb") as f:
                        audio_bytes = f.read()
                    st.audio(audio_bytes, format="audio/mp3")
                else:
                    # 音频占位 + 播放按钮
                    st.markdown(
                        "<div style='text-align:center; padding:8px; background-color:rgba(255,248,220,0.5); border-radius:12px;'>"
                        "<p style='font-size:24px; margin:0;'>🔊</p>"
                        "</div>",
                        unsafe_allow_html=True
                    )
                
                # 学习按钮（大按钮）
                if st.button(
                    "📖 学习",
                    key=f"learn_word_{word['id']}",
                    use_container_width=True,
                    type="primary"
                ):
                    # 记录学习到学习日志
                    if current_kid_id:
                        db.add_learning_log(
                            kid_id=current_kid_id,
                            content_type="words",
                            content_id=word["id"],
                            event_type="播放开始"
                        )
                    
                    word_display = word['word']
                    if word.get("word_en"):
                        word_display += f" ({word['word_en']})"
                    
                    st.toast(f"🌟 开始学习: {word_display}")
                    st.balloons()
