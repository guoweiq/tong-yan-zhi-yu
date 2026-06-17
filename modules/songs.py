"""
儿歌馆模块
管理儿歌的分类展示、歌词显示、音频播放和收藏功能
使用大按钮设计，适合幼儿点击
"""

import streamlit as st
from pathlib import Path

from database.db_manager import DBManager
from config import CONTENT_CATEGORIES, CATEGORY_COLORS, CATEGORY_ICONS


# ==================== 模块级常量 ====================
# 分类颜色映射（局部缓存，提高性能）
_SONG_COLORS = {
    "经典儿歌": "#FF6B6B",
    "英文儿歌": "#4ECDC4",
    "睡前音乐": "#9B59B6",
    "律动歌曲": "#FF9F43",
}

_SONG_ICONS = {
    "经典儿歌": "🎵",
    "英文儿歌": "🎶",
    "睡前音乐": "🌙",
    "律动歌曲": "💃",
}


def show_songs_library():
    """
    显示儿歌馆主界面
    包含：分类筛选、儿歌列表、歌词展示、收藏功能
    """
    # 页面标题
    st.header("🎵 儿歌馆")
    st.caption("🌈 丰富的中英文儿歌，陪伴孩子快乐成长")
    
    db = DBManager()
    
    # 检查当前幼儿
    current_kid_id = st.session_state.get("current_kid_id")
    if current_kid_id:
        kid = db.get_kid(current_kid_id)
        if kid:
            st.info(f"🎯 当前为 **{kid['name']}** 展示内容")
    
    # ==================== 分类筛选 - 大按钮式标签 ====================
    categories = ["全部"] + CONTENT_CATEGORIES.get("songs", [])
    
    st.subheader("🎼 选择分类")
    cols = st.columns(len(categories))
    
    for idx, cat in enumerate(categories):
        with cols[idx]:
            color = _SONG_COLORS.get(cat, "#FF6B6B")
            icon = _SONG_ICONS.get(cat, "🎵")
            if cat == "全部":
                color = "#FF6B6B"
                icon = "🌈"
            
            btn_label = f"{icon} {cat}"
            if st.button(btn_label, key=f"cat_{cat}", use_container_width=True):
                st.session_state["song_category"] = cat
                st.rerun()
    
    # 获取选中的分类
    selected_category = st.session_state.get("song_category", "全部")
    
    # 显示当前分类
    st.markdown(
        f"<p style='font-size:20px; color:#FF6B6B; font-weight:bold;'>📂 当前分类: {selected_category}</p>",
        unsafe_allow_html=True
    )
    
    # ==================== 获取儿歌列表 ====================
    if selected_category == "全部":
        songs = db.get_songs()
    else:
        songs = db.get_songs(category=selected_category)
    
    if not songs:
        st.info("🎵 该分类下暂无儿歌，试试其他分类吧！")
        return
    
    st.divider()
    
    # ==================== 显示儿歌列表 - 卡片式布局 ====================
    for song in songs:
        color = _SONG_COLORS.get(song.get("category", ""), "#FF6B6B")
        icon = _SONG_ICONS.get(song.get("category", ""), "🎵")
        
        with st.container(border=True):
            col1, col2 = st.columns([3, 1])
            
            with col1:
                # 标题
                st.markdown(
                    f"<h3 style='color:{color}; margin-bottom:4px;'>{icon} {song['title']}</h3>",
                    unsafe_allow_html=True
                )
                # 英文标题
                if song.get("title_en"):
                    st.markdown(
                        f"<p style='color:#888; font-size:16px;'>🇬🇧 {song['title_en']}</p>",
                        unsafe_allow_html=True
                    )
                
                # 分类标签
                if song.get("category"):
                    st.markdown(
                        f"<span style='background-color:{color}22; color:{color}; padding:4px 12px; "
                        f"border-radius:20px; font-size:14px; font-weight:bold;'>🏷️ {song['category']}</span>",
                        unsafe_allow_html=True
                    )
            
            with col2:
                # 音频播放区域
                if song.get("audio_path") and Path(song["audio_path"]).exists():
                    with open(song["audio_path"], "rb") as f:
                        audio_bytes = f.read()
                    st.audio(audio_bytes, format="audio/mp3")
                else:
                    # 音频占位
                    st.markdown(
                        "<div style='text-align:center; padding:16px; background-color:rgba(255,248,220,0.5); "
                        "border-radius:20px;'>"
                        "<p style='font-size:40px; margin:0;'>🎶</p>"
                        "<p style='color:#888; font-size:14px; margin:0;'>🎵 暂无音频</p>"
                        "</div>",
                        unsafe_allow_html=True
                    )
            
            # ==================== 歌词展示 ====================
            if song.get("lyrics"):
                with st.expander("📖 查看歌词"):
                    st.markdown(
                        "<div style='background-color:rgba(255,248,220,0.5); padding:16px; border-radius:20px;'>",
                        unsafe_allow_html=True
                    )
                    # 中文歌词
                    st.markdown(f"<h4 style='color:#FF6B6B;'>🇨🇳 中文歌词</h4>", unsafe_allow_html=True)
                    st.markdown(
                        f"<pre style='font-size:18px; line-height:2; background:transparent; border:none;'>"
                        f"{song['lyrics']}</pre>",
                        unsafe_allow_html=True
                    )
                    
                    # 英文歌词
                    if song.get("lyrics_en"):
                        st.divider()
                        st.markdown(f"<h4 style='color:#4ECDC4;'>🇬🇧 英文歌词</h4>", unsafe_allow_html=True)
                        st.markdown(
                            f"<pre style='font-size:18px; line-height:2; background:transparent; border:none;'>"
                            f"{song['lyrics_en']}</pre>",
                            unsafe_allow_html=True
                        )
                    st.markdown("</div>", unsafe_allow_html=True)
            
            # ==================== 操作按钮 - 大按钮设计 ====================
            col1, col2, col3 = st.columns(3)
            
            with col1:
                # 播放按钮（大按钮）
                if st.button(
                    "▶️ 播放",
                    key=f"play_song_{song['id']}",
                    use_container_width=True,
                    type="primary"
                ):
                    st.session_state["current_song"] = song["id"]
                    # 记录播放开始到学习日志
                    if current_kid_id:
                        db.add_learning_log(
                            kid_id=current_kid_id,
                            content_type="songs",
                            content_id=song["id"],
                            event_type="播放开始"
                        )
                    st.toast(f"🎵 开始播放《{song['title']}》！")
            
            with col2:
                # 收藏按钮（大按钮）
                if st.button(
                    "❤️ 收藏",
                    key=f"fav_song_{song['id']}",
                    use_container_width=True
                ):
                    # 记录收藏到学习日志
                    if current_kid_id:
                        db.add_learning_log(
                            kid_id=current_kid_id,
                            content_type="songs",
                            content_id=song["id"],
                            event_type="收藏"
                        )
                        st.toast(f"💖 {kid['name']} 已收藏《{song['title']}》！")
                    else:
                        st.toast(f"💖 已收藏《{song['title']}》！")
                        st.info("💡 在幼儿档案中选择宝贝，收藏将记录到学习日志中")
            
            with col3:
                # 歌词按钮（大按钮）
                if song.get("lyrics"):
                    if st.button(
                        "📖 歌词",
                        key=f"lyrics_song_{song['id']}",
                        use_container_width=True
                    ):
                        st.session_state["show_lyrics_song_id"] = song["id"]
                        st.rerun()
    
    # ==================== 歌词弹窗展示 ====================
    show_lyrics_id = st.session_state.get("show_lyrics_song_id")
    if show_lyrics_id:
        song = db.get_song(show_lyrics_id)
        if song and song.get("lyrics"):
            st.divider()
            st.subheader(f"📖 {song['title']} - 歌词")
            
            with st.container(border=True):
                st.markdown(
                    "<div style='background-color:rgba(255,248,220,0.5); padding:24px; border-radius:20px;'>",
                    unsafe_allow_html=True
                )
                st.markdown(f"<h4 style='color:#FF6B6B;'>🇨🇳 中文歌词</h4>", unsafe_allow_html=True)
                st.markdown(
                    f"<pre style='font-size:20px; line-height:2.2; background:transparent; border:none;'>"
                    f"{song['lyrics']}</pre>",
                    unsafe_allow_html=True
                )
                
                if song.get("lyrics_en"):
                    st.divider()
                    st.markdown(f"<h4 style='color:#4ECDC4;'>🇬🇧 英文歌词</h4>", unsafe_allow_html=True)
                    st.markdown(
                        f"<pre style='font-size:20px; line-height:2.2; background:transparent; border:none;'>"
                        f"{song['lyrics_en']}</pre>",
                        unsafe_allow_html=True
                    )
                st.markdown("</div>", unsafe_allow_html=True)
            
            if st.button("❌ 关闭歌词", use_container_width=True):
                st.session_state.pop("show_lyrics_song_id", None)
                st.rerun()


def show_song_player(song_id: int):
    """
    显示儿歌播放器（独立播放器模式）
    
    参数:
        song_id: 儿歌ID
    """
    db = DBManager()
    song = db.get_song(song_id)
    
    if not song:
        st.error("😢 儿歌不存在")
        return
    
    st.header(f"🎵 {song['title']}")
    
    # 音频播放
    if song.get("audio_path") and Path(song["audio_path"]).exists():
        with open(song["audio_path"], "rb") as f:
            audio_bytes = f.read()
        st.audio(audio_bytes, format="audio/mp3")
    else:
        st.info("🎵 暂无音频文件")
    
    # 歌词展示
    if song.get("lyrics"):
        st.markdown("---")
        st.markdown("### 📖 歌词")
        with st.container(border=True):
            st.markdown(f"<h4 style='color:#FF6B6B;'>🇨🇳 中文</h4>", unsafe_allow_html=True)
            st.markdown(song["lyrics"])
            
            if song.get("lyrics_en"):
                st.divider()
                st.markdown(f"<h4 style='color:#4ECDC4;'>🇬🇧 English</h4>", unsafe_allow_html=True)
                st.markdown(song["lyrics_en"])
