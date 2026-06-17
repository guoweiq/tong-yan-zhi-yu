"""
童言稚语播放器 - 全局配置文件
版本: v1.6.0
"""

import os
from pathlib import Path

# ==================== 版本信息 ====================
VERSION = "v1.6.0"
APP_NAME = "童言稚语播放器"
APP_DESCRIPTION = "专为幼儿设计的多媒体学习播放器"

# ==================== 功能限制配置 ====================
# 默认单次播放时长限制（分钟）
DEFAULT_DURATION_LIMIT = 15

# 支持的最大幼儿数量
MAX_KIDS_COUNT = 4

# 文件大小限制（字节）
FILE_SIZE_LIMIT = {
    "mp3": 5 * 1024 * 1024,      # 5MB
    "image": 2 * 1024 * 1024,    # 2MB
}

# ==================== 路径配置 ====================
# 项目根目录
BASE_DIR = Path(__file__).parent.resolve()

# 数据库路径
DATABASE_PATH = BASE_DIR / "assets" / "data" / "tongyan.db"

# 资源路径
ASSETS_DIR = BASE_DIR / "assets"
IMAGES_DIR = ASSETS_DIR / "images"
AUDIO_DIR = ASSETS_DIR / "audio"
DATA_DIR = ASSETS_DIR / "data"

# 上传文件存储路径
UPLOAD_DIR = BASE_DIR / "uploads"

# ==================== 安全配置 ====================
# 密码哈希盐值
# 生产环境应通过环境变量 TONGYAN_PASSWORD_SALT 设置自定义盐值
# 例如: export TONGYAN_PASSWORD_SALT="your_custom_salt_here"
# 如果未设置环境变量，将使用以下默认值（仅用于开发/测试环境）
PASSWORD_SALT = os.environ.get(
    "TONGYAN_PASSWORD_SALT",
    "tongyan_player_salt_2024_v15"  # 默认盐值，生产环境请务必通过环境变量覆盖
)

# ==================== 应用配置 ====================
# 支持的文件类型
SUPPORTED_AUDIO_TYPES = [".mp3", ".wav", ".ogg"]
SUPPORTED_IMAGE_TYPES = [".png", ".jpg", ".jpeg", ".gif", ".webp"]

# 内容分类
CONTENT_CATEGORIES = {
    "songs": ["经典儿歌", "英文儿歌", "睡前音乐", "律动歌曲"],
    "books": ["童话故事", "科普绘本", "国学经典", "英文绘本"],
    "words": ["动物", "水果", "颜色", "数字", "交通工具", "日常用品", "家庭"],
    "themes": ["启蒙认知", "语言发展", "数学思维", "艺术创造", "科学探索"],
}

# 事件类型
EVENT_TYPES = ["播放开始", "播放完成", "暂停", "继续", "跳过", "收藏", "取消收藏"]

# ==================== 界面配置 ====================
# Streamlit页面配置
PAGE_CONFIG = {
    "page_title": APP_NAME,
    "page_icon": "🎵",
    "layout": "wide",
    "initial_sidebar_state": "expanded",
}

# ==================== 温馨卡通风格配色 ====================
# 主色调
PRIMARY_COLOR = "#FF6B6B"          # 珊瑚红 - 主按钮、强调色
SECONDARY_COLOR = "#4ECDC4"        # 青绿色 - 次要元素
ACCENT_COLOR = "#FF9F43"           # 橙色 - 高亮
BACKGROUND_COLOR = "#FFF8DC"       # 玉米丝色 - 背景
CARD_BACKGROUND = "rgba(255, 255, 255, 0.85)"  # 卡片背景

# 分类颜色映射
CATEGORY_COLORS = {
    # 儿歌分类
    "经典儿歌": "#FF6B6B",
    "英文儿歌": "#4ECDC4",
    "睡前音乐": "#9B59B6",
    "律动歌曲": "#FF9F43",
    # 绘本分类
    "童话故事": "#FF6B6B",
    "科普绘本": "#4ECDC4",
    "国学经典": "#FF9F43",
    "英文绘本": "#9B59B6",
    # 单词分类
    "动物": "#FF6B6B",
    "水果": "#4ECDC4",
    "颜色": "#9B59B6",
    "数字": "#FF9F43",
    "交通工具": "#3498DB",
    "日常用品": "#2ECC71",
    "家庭": "#E74C3C",
}

# 分类图标映射
CATEGORY_ICONS = {
    "动物": "🐾",
    "水果": "🍎",
    "颜色": "🎨",
    "数字": "🔢",
    "交通工具": "🚗",
    "日常用品": "🏠",
    "家庭": "👨‍👩‍👧‍👦",
    "经典儿歌": "🎵",
    "英文儿歌": "🎶",
    "睡前音乐": "🌙",
    "律动歌曲": "💃",
    "童话故事": "📖",
    "科普绘本": "🔬",
    "国学经典": "📜",
    "英文绘本": "🇬🇧",
}
