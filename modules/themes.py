"""
主题推荐模块
根据幼儿信息推荐学习内容
"""

import streamlit as st
from datetime import datetime

from database.db_manager import DBManager
from config import CONTENT_CATEGORIES
from utils.helpers import calculate_age


# 主题颜色映射
THEME_COLORS = {
    "启蒙认知": "#FF6B6B",
    "语言发展": "#4ECDC4",
    "数学思维": "#FF9F43",
    "艺术创造": "#9B59B6",
    "科学探索": "#3498DB",
}

# 主题图标
THEME_ICONS = {
    "启蒙认知": "🧠",
    "语言发展": "🗣️",
    "数学思维": "🔢",
    "艺术创造": "🎨",
    "科学探索": "🔬",
}


def show_themes_recommendation():
    """
    显示主题推荐界面
    """
    st.header("🎯 主题推荐")
    st.caption("🌟 根据宝贝年龄，推荐最适合的学习内容")
    
    db = DBManager()
    
    # 选择幼儿
    kids = db.get_all_kids()
    if not kids:
        st.warning("👶 请先添加幼儿档案")
        return
    
    kid_names = {k["id"]: f"{k['name']} ({k.get('nickname', '')})" for k in kids}
    selected_kid_id = st.selectbox(
        "👶 选择幼儿",
        options=list(kid_names.keys()),
        format_func=lambda x: kid_names[x],
    )
    
    kid = db.get_kid(selected_kid_id)
    age = calculate_age(kid["birth_year"]) if kid.get("birth_year") else None
    
    st.divider()
    
    # 根据年龄推荐主题
    if age is not None:
        st.subheader(f"🎉 为 {kid['name']} 推荐（{age}岁）")
        
        if age <= 2:
            recommended_themes = ["启蒙认知", "语言发展"]
            st.info("👶 这个阶段建议以感官刺激和语言启蒙为主")
        elif age <= 4:
            recommended_themes = ["语言发展", "数学思维", "艺术创造"]
            st.info("🧒 这个阶段可以开始培养逻辑思维和创造力")
        else:
            recommended_themes = ["科学探索", "数学思维", "艺术创造"]
            st.info("👦 这个阶段可以接触更多知识性内容")
    else:
        recommended_themes = CONTENT_CATEGORIES.get("themes", [])
    
    # 显示推荐主题 - 卡片式布局
    for theme in recommended_themes:
        color = THEME_COLORS.get(theme, "#FF6B6B")
        icon = THEME_ICONS.get(theme, "🌟")
        
        with st.container(border=True):
            col1, col2 = st.columns([1, 3])
            
            with col1:
                st.markdown(f"<p style='text-align:center; font-size:80px; margin:0;'>{icon}</p>", unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"<h3 style='color:{color}; margin:4px 0;'>{icon} {theme}</h3>", unsafe_allow_html=True)
                
                # 根据主题推荐具体内容
                if theme == "启蒙认知":
                    st.markdown("<p style='font-size:18px;'>🎨 <b>颜色认知卡片</b> - 认识红、黄、蓝等基本颜色</p>", unsafe_allow_html=True)
                    st.markdown("<p style='font-size:18px;'>🐾 <b>动物叫声识别</b> - 听声音猜动物</p>", unsafe_allow_html=True)
                    st.markdown("<p style='font-size:18px;'>🎵 <b>简单儿歌跟唱</b> - 培养音乐感知</p>", unsafe_allow_html=True)
                elif theme == "语言发展":
                    st.markdown("<p style='font-size:18px;'>💬 <b>日常用语学习</b> - 学习基本问候语</p>", unsafe_allow_html=True)
                    st.markdown("<p style='font-size:18px;'>📚 <b>故事绘本阅读</b> - 培养阅读兴趣</p>", unsafe_allow_html=True)
                    st.markdown("<p style='font-size:18px;'>🎤 <b>儿歌歌词朗诵</b> - 锻炼语言表达能力</p>", unsafe_allow_html=True)
                elif theme == "数学思维":
                    st.markdown("<p style='font-size:18px;'>🔢 <b>数字认知卡片</b> - 认识1-10的数字</p>", unsafe_allow_html=True)
                    st.markdown("<p style='font-size:18px;'>🔷 <b>形状配对游戏</b> - 认识基本几何形状</p>", unsafe_allow_html=True)
                    st.markdown("<p style='font-size:18px;'>🎵 <b>简单计数儿歌</b> - 在歌曲中学习数数</p>", unsafe_allow_html=True)
                elif theme == "艺术创造":
                    st.markdown("<p style='font-size:18px;'>🎵 <b>音乐律动</b> - 跟随音乐舞动身体</p>", unsafe_allow_html=True)
                    st.markdown("<p style='font-size:18px;'>🎨 <b>色彩感知</b> - 探索颜色的混合与搭配</p>", unsafe_allow_html=True)
                    st.markdown("<p style='font-size:18px;'>🥁 <b>节奏游戏</b> - 用身体打节拍</p>", unsafe_allow_html=True)
                elif theme == "科学探索":
                    st.markdown("<p style='font-size:18px;'>🌿 <b>自然声音识别</b> - 认识风雨雷电等自然声音</p>", unsafe_allow_html=True)
                    st.markdown("<p style='font-size:18px;'>🔬 <b>科普绘本</b> - 了解身边的科学现象</p>", unsafe_allow_html=True)
                    st.markdown("<p style='font-size:18px;'>🔍 <b>观察记录</b> - 培养观察力和记录习惯</p>", unsafe_allow_html=True)
                
                if st.button(f"🔍 查看{theme}相关内容", key=f"theme_{theme}", use_container_width=True):
                    st.session_state["selected_theme"] = theme
                    st.toast(f"🌟 已选择主题: {theme}")
