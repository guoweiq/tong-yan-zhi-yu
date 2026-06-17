"""
学习记录模块
记录和展示幼儿的学习活动
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

from database.db_manager import DBManager


def show_learning_records():
    """
    显示学习记录界面
    """
    st.header("📊 学习记录")
    st.caption("📈 追踪学习进度，见证宝贝的成长足迹")
    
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
    
    # 时间范围选择
    time_range = st.selectbox(
        "📅 时间范围",
        ["今天", "最近7天", "最近30天", "全部"],
    )
    
    # 获取记录
    if time_range == "今天":
        logs = db.get_learning_logs(kid_id=selected_kid_id, limit=50)
        logs = [l for l in logs if l["timestamp"].startswith(datetime.now().strftime("%Y-%m-%d"))]
    elif time_range == "最近7天":
        logs = db.get_recent_activity(selected_kid_id, days=7)
    elif time_range == "最近30天":
        logs = db.get_recent_activity(selected_kid_id, days=30)
    else:
        logs = db.get_learning_logs(kid_id=selected_kid_id, limit=200)
    
    # 显示统计
    st.divider()
    st.subheader("📈 学习统计")
    
    stats = db.get_learning_stats(selected_kid_id)
    if stats["details"]:
        stats_df = pd.DataFrame(stats["details"])
        
        # 统计卡片
        col1, col2, col3 = st.columns(3)
        
        with col1:
            total_events = sum(s["count"] for s in stats["details"])
            st.metric("📊 总活动数", total_events)
        
        with col2:
            total_duration = sum(s["total_duration"] or 0 for s in stats["details"])
            minutes = total_duration // 60
            seconds = total_duration % 60
            st.metric("⏱️ 总时长", f"{minutes}分{seconds}秒")
        
        with col3:
            content_types = len(stats["details"])
            st.metric("📚 内容类型", content_types)
        
        # 显示图表
        st.subheader("📊 学习内容分布")
        chart_data = stats_df.set_index("content_type")["count"]
        st.bar_chart(chart_data)
        
        # 显示各类型详情
        st.subheader("📋 各类型详情")
        for detail in stats["details"]:
            with st.container(border=True):
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.markdown(f"<h4 style='color:#FF6B6B; margin:0;'>{detail['content_type']}</h4>", unsafe_allow_html=True)
                with col2:
                    st.markdown(f"<p style='font-size:18px;'>📊 <b>{detail['count']}</b> 次活动</p>", unsafe_allow_html=True)
                with col3:
                    duration = detail.get('total_duration') or 0
                    minutes = duration // 60
                    st.markdown(f"<p style='font-size:18px;'>⏱️ <b>{minutes}</b> 分钟</p>", unsafe_allow_html=True)
    else:
        st.info("📊 暂无学习记录，快去开始学习吧！")
    
    # 显示详细记录
    st.divider()
    st.subheader("📝 详细记录")
    
    if logs:
        df = pd.DataFrame(logs)
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        df = df.sort_values("timestamp", ascending=False)
        
        st.dataframe(
            df[["timestamp", "content_type", "event_type", "duration"]],
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("📝 该时间段内暂无记录")
