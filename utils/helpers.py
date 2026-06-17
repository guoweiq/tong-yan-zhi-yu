"""
工具函数模块
提供通用辅助功能
"""

import hashlib
import base64
import os
from pathlib import Path
from datetime import datetime, timedelta

from config import PASSWORD_SALT, SUPPORTED_AUDIO_TYPES, SUPPORTED_IMAGE_TYPES, FILE_SIZE_LIMIT


def hash_password(password: str) -> str:
    """
    对密码进行哈希处理
    
    参数:
        password: 原始密码字符串
        
    返回:
        哈希后的密码字符串
    """
    salted = f"{password}{PASSWORD_SALT}"
    return hashlib.sha256(salted.encode("utf-8")).hexdigest()


def format_duration(seconds: int) -> str:
    """
    将秒数格式化为可读的时间字符串
    
    参数:
        seconds: 秒数
        
    返回:
        格式化后的时间字符串，如 "05:30"
    """
    minutes = seconds // 60
    secs = seconds % 60
    return f"{minutes:02d}:{secs:02d}"


def get_file_size(file_path: str) -> int:
    """
    获取文件大小（字节）
    
    参数:
        file_path: 文件路径
        
    返回:
        文件大小（字节），文件不存在返回-1
    """
    path = Path(file_path)
    if path.exists():
        return path.stat().st_size
    return -1


def validate_file_type(file_path: str, file_type: str = "audio") -> bool:
    """
    验证文件类型是否支持
    
    参数:
        file_path: 文件路径
        file_type: 文件类型，可选 "audio" 或 "image"
        
    返回:
        是否支持该文件类型
    """
    path = Path(file_path)
    suffix = path.suffix.lower()
    
    if file_type == "audio":
        return suffix in SUPPORTED_AUDIO_TYPES
    elif file_type == "image":
        return suffix in SUPPORTED_IMAGE_TYPES
    return False


def check_file_size(file_path: str, file_type: str = "mp3") -> bool:
    """
    检查文件大小是否超过限制
    
    参数:
        file_path: 文件路径
        file_type: 文件类型键名
        
    返回:
        是否在限制范围内
    """
    size = get_file_size(file_path)
    limit = FILE_SIZE_LIMIT.get(file_type, 5 * 1024 * 1024)
    return 0 < size <= limit


def generate_id() -> str:
    """
    生成唯一ID
    
    返回:
        基于时间戳和随机数的唯一标识符
    """
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S%f")
    random_part = os.urandom(4).hex()
    return f"{timestamp}{random_part}"


def format_datetime(dt: datetime = None, fmt: str = "%Y-%m-%d %H:%M:%S") -> str:
    """
    格式化日期时间
    
    参数:
        dt: datetime对象，默认为当前时间
        fmt: 格式化字符串
        
    返回:
        格式化后的日期时间字符串
    """
    if dt is None:
        dt = datetime.now()
    return dt.strftime(fmt)


def calculate_age(birth_year: int) -> int:
    """
    根据出生年份计算年龄
    
    参数:
        birth_year: 出生年份
        
    返回:
        当前年龄
    """
    current_year = datetime.now().year
    return current_year - birth_year


def encode_image_base64(image_path: str) -> str:
    """
    将图片文件编码为base64字符串
    
    参数:
        image_path: 图片文件路径
        
    返回:
        base64编码的字符串，失败返回空字符串
    """
    try:
        with open(image_path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")
    except Exception:
        return ""


def safe_filename(filename: str) -> str:
    """
    生成安全的文件名（去除非法字符和路径遍历风险）
    
    参数:
        filename: 原始文件名
        
    返回:
        处理后的安全文件名
    """
    if not filename or not filename.strip():
        return "unnamed"
    
    # 去除路径分隔符和路径遍历字符
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '')
    
    # 去除路径遍历序列
    filename = filename.replace('..', '')
    
    # 去除首尾空格和点
    filename = filename.strip('. ')
    
    # 如果文件名为空，返回默认名称
    if not filename:
        return "unnamed"
    
    return filename


def get_category_label(category_key: str, content_type: str = "songs") -> str:
    """
    获取分类的中文标签
    
    参数:
        category_key: 分类键名
        content_type: 内容类型
        
    返回:
        分类中文标签
    """
    from config import CONTENT_CATEGORIES
    categories = CONTENT_CATEGORIES.get(content_type, [])
    # 简单返回，实际可根据映射表处理
    return category_key if category_key in categories else "其他"
