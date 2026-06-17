"""
智能推荐模块 (v1.5)
基于学习记录和幼儿信息提供个性化推荐
"""

import streamlit as st
from datetime import datetime, timedelta
from collections import Counter

from database.db_manager import DBManager
from config import CONTENT_CATEGORIES
from utils.helpers import calculate_age


# 内容类型图标
TYPE_ICONS = {
    "儿歌": "🎵",
    "绘本": "📚",
    "单词卡": "🔤",
    "歌曲": "🎵",
    "书籍": "📚",
}


def show_smart_recommendation():
    """
    显示智能推荐界面
    """
    st.header("🤖 智能推荐")
    st.caption("✨ 基于学习记录和幼儿特点的个性化推荐")
    
    db = DBManager()
    
    # 选择幼儿
    kids = db.get_all_kids()
    if not kids:
        st.warning("👶 请先添加幼儿档案")
        return
    
    kid_names = {k["id"]: k["name"] for k in kids}
    selected_kid_id = st.selectbox(
        "👶 选择幼儿",
        options=list(kid_names.keys()),
        format_func=lambda x: kid_names[x],
    )
    
    kid = db.get_kid(selected_kid_id)
    age = calculate_age(kid["birth_year"]) if kid.get("birth_year") else None
    
    st.divider()
    
    # 分析学习偏好
    st.subheader("📊 学习偏好分析")
    
    # 获取最近30天的学习记录
    recent_logs = db.get_recent_activity(selected_kid_id, days=30)
    
    if recent_logs:
        # 统计内容类型偏好
        content_types = [log["content_type"] for log in recent_logs]
        type_counter = Counter(content_types)
        
        # 显示偏好图表
        st.bar_chart({k: v for k, v in type_counter.most_common()})
        
        # 最常学习的内容
        st.markdown("<h4 style='color:#FF6B6B;'>📊 最常学习的内容类型：</h4>", unsafe_allow_html=True)
        for content_type, count in type_counter.most_common(3):
            icon = TYPE_ICONS.get(content_type, "📚")
            st.markdown(f"<p style='font-size:18px;'>{icon} <b>{content_type}</b>: {count} 次</p>", unsafe_allow_html=True)
    else:
        st.info("📊 暂无足够的学习记录进行分析，开始学习后会有更多推荐哦！")
    
    st.divider()
    
    # 生成推荐
    st.subheader("🌟 今日推荐")
    
    recommendations = generate_recommendations(db, selected_kid_id, age)
    
    if recommendations:
        for rec in recommendations:
            icon = TYPE_ICONS.get(rec['type'], "📚")
            
            with st.container(border=True):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.markdown(f"<h3 style='color:#FF6B6B; margin:0;'>{icon} {rec['title']}</h3>", unsafe_allow_html=True)
                    st.markdown(f"<p style='font-size:18px;'>📁 <b>类型:</b> {rec['type']}</p>", unsafe_allow_html=True)
                    st.markdown(f"<p style='font-size:18px;'>💡 <b>推荐理由:</b> {rec['reason']}</p>", unsafe_allow_html=True)
                
                with col2:
                    st.markdown(f"<p style='text-align:center; font-size:48px; margin:0;'>⭐</p>", unsafe_allow_html=True)
                    st.markdown(f"<p style='text-align:center; font-size:24px; font-weight:bold; color:#FF6B6B;'>匹配度 {rec['score']}%</p>", unsafe_allow_html=True)
                    
                    if st.button("🔍 查看", key=f"rec_{rec['id']}", use_container_width=True):
                        st.session_state["recommendation_selected"] = rec
                        st.toast(f"🌟 已选择: {rec['title']}")
    else:
        st.info("🌟 暂无推荐内容，开始使用后会有更多个性化推荐！")


def generate_recommendations(db: DBManager, kid_id: int, age: int = None) -> list:
    """
    生成个性化推荐
    
    参数:
        db: 数据库管理器
        kid_id: 幼儿ID
        age: 幼儿年龄
        
    返回:
        推荐列表
    """
    recommendations = []
    
    # 1. 基于年龄的推荐
    if age is not None:
        if age <= 2:
            # 推荐启蒙类内容
            words = db.get_words(category="颜色", is_builtin=1)
            for word in words[:2]:
                recommendations.append({
                    "id": f"word_{word['id']}",
                    "title": word["word"],
                    "type": "单词卡",
                    "reason": f"适合{age}岁幼儿的启蒙认知",
                    "score": 95,
                    "content_id": word["id"],
                    "content_type": "words",
                })
        elif age <= 4:
            # 推荐故事和儿歌
            songs = db.get_songs(category="经典儿歌", is_builtin=1)
            for song in songs[:2]:
                recommendations.append({
                    "id": f"song_{song['id']}",
                    "title": song["title"],
                    "type": "儿歌",
                    "reason": "经典儿歌有助于语言发展",
                    "score": 90,
                    "content_id": song["id"],
                    "content_type": "songs",
                })
    
    # 2. 基于学习记录的推荐（推荐未学习过的类型）
    recent_logs = db.get_recent_activity(kid_id, days=7)
    if recent_logs:
        learned_types = set(log["content_type"] for log in recent_logs)
        all_types = {"songs", "books", "words"}
        missing_types = all_types - learned_types
        
        for content_type in missing_types:
            if content_type == "books":
                books = db.get_books(is_builtin=1)
                if books:
                    recommendations.append({
                        "id": f"book_{books[0]['id']}",
                        "title": books[0]["title"],
                        "type": "绘本",
                        "reason": "近期未阅读绘本，推荐尝试",
                        "score": 85,
                        "content_id": books[0]["id"],
                        "content_type": "books",
                    })
    
    # 3. 如果推荐不足，补充默认推荐
    if len(recommendations) < 3:
        songs = db.get_songs(is_builtin=1)
        for song in songs:
            if len(recommendations) >= 5:
                break
            rec_id = f"song_{song['id']}"
            if not any(r["id"] == rec_id for r in recommendations):
                recommendations.append({
                    "id": rec_id,
                    "title": song["title"],
                    "type": "儿歌",
                    "reason": "热门推荐",
                    "score": 70,
                    "content_id": song["id"],
                    "content_type": "songs",
                })
    
    # 按匹配度排序
    recommendations.sort(key=lambda x: x["score"], reverse=True)
    return recommendations[:5]


def get_next_content(db: DBManager, kid_id: int, current_type: str = None) -> dict:
    """
    获取下一个推荐内容（用于自动播放）
    
    参数:
        db: 数据库管理器
        kid_id: 幼儿ID
        current_type: 当前内容类型
        
    返回:
        下一个内容的信息
    """
    recommendations = generate_recommendations(db, kid_id)
    
    if not recommendations:
        return None
    
    # 优先推荐不同类型
    if current_type:
        for rec in recommendations:
            if rec["content_type"] != current_type:
                return rec
    
    return recommendations[0]
