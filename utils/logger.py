"""
童言稚语播放器 - 错误日志系统
使用Python标准库logging实现
提供温馨卡通风格的日志记录功能

版本: v1.5.3
"""

import logging
import logging.handlers
import os
import sys
from pathlib import Path
from datetime import datetime
from functools import lru_cache

# ==================== 日志配置 ====================
# 日志文件路径
LOG_DIR = Path(__file__).parent.parent / "assets" / "logs"
LOG_FILE = LOG_DIR / "tongyan.log"

# 日志格式：时间 [级别] 模块名: 消息
LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# 日志轮转配置
MAX_BYTES = 5 * 1024 * 1024  # 最大5MB
BACKUP_COUNT = 3             # 保留3个备份


def _ensure_log_dir():
    """确保日志目录存在，失败时不抛异常"""
    try:
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        return True
    except (OSError, PermissionError):
        # 云环境或只读文件系统，优雅降级
        return False


def _create_handler():
    """
    创建日志处理器
    使用RotatingFileHandler实现日志轮转
    """
    if not _ensure_log_dir():
        # 日志目录不可写，跳过文件处理器
        return None
    
    # 创建轮转文件处理器
    handler = logging.handlers.RotatingFileHandler(
        filename=LOG_FILE,
        maxBytes=MAX_BYTES,
        backupCount=BACKUP_COUNT,
        encoding="utf-8",
    )
    
    # 设置日志格式
    formatter = logging.Formatter(LOG_FORMAT, datefmt=DATE_FORMAT)
    handler.setFormatter(formatter)
    
    return handler


# 全局处理器实例（单例）
_file_handler = None


def _get_file_handler():
    """获取全局文件处理器实例"""
    global _file_handler
    if _file_handler is None:
        _file_handler = _create_handler()
    return _file_handler


@lru_cache(maxsize=32)
def get_logger(name: str = "tongyan") -> logging.Logger:
    """
    获取日志记录器
    
    参数:
        name: 日志记录器名称，通常使用模块名
        
    返回:
        配置好的Logger实例
    """
    logger = logging.getLogger(name)
    
    # 避免重复添加处理器
    if not logger.handlers:
        # 设置日志级别
        logger.setLevel(logging.DEBUG)
        
        # 添加文件处理器（可能为None）
        file_handler = _get_file_handler()
        if file_handler:
            logger.addHandler(file_handler)
        
        # 添加控制台处理器（仅ERROR及以上级别）
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.ERROR)
        console_formatter = logging.Formatter(
            "\033[1;31m[童言稚语] %(levelname)s: %(message)s\033[0m"
        )
        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)
    
    return logger


# ==================== 便捷日志函数 ====================

def log_debug(message: str, module: str = "tongyan"):
    """
    记录DEBUG级别日志
    
    参数:
        message: 日志消息
        module: 模块名称
    """
    logger = get_logger(module)
    logger.debug(message)


def log_info(message: str, module: str = "tongyan"):
    """
    记录INFO级别日志
    
    参数:
        message: 日志消息
        module: 模块名称
    """
    logger = get_logger(module)
    logger.info(message)


def log_warning(message: str, module: str = "tongyan"):
    """
    记录WARNING级别日志
    
    参数:
        message: 日志消息
        module: 模块名称
    """
    logger = get_logger(module)
    logger.warning(message)


def log_error(message: str, module: str = "tongyan", exc_info: bool = False):
    """
    记录ERROR级别日志
    
    参数:
        message: 日志消息
        module: 模块名称
        exc_info: 是否包含异常信息
    """
    logger = get_logger(module)
    logger.error(message, exc_info=exc_info)


# ==================== 装饰器 ====================

def log_db_operation(operation_name: str):
    """
    数据库操作日志装饰器
    自动捕获异常并记录ERROR日志
    
    使用示例:
        @log_db_operation("添加幼儿档案")
        def add_kid(...):
            ...
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            try:
                result = func(*args, **kwargs)
                log_info(f"数据库操作成功: {operation_name}", module="db")
                return result
            except Exception as e:
                log_error(
                    f"数据库操作异常: {operation_name} - {str(e)}",
                    module="db",
                    exc_info=True
                )
                raise
        return wrapper
    return decorator


def log_file_upload(module_name: str = "upload"):
    """
    文件上传日志装饰器
    记录文件名和大小
    
    使用示例:
        @log_file_upload()
        def process_upload(file, ...):
            ...
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            # 尝试从参数中提取文件信息
            file_info = ""
            for arg in args:
                if hasattr(arg, 'name'):
                    file_name = getattr(arg, 'name', 'unknown')
                    file_size = len(arg.getvalue()) if hasattr(arg, 'getvalue') else 0
                    file_size_mb = file_size / (1024 * 1024)
                    file_info = f"文件名: {file_name}, 大小: {file_size_mb:.2f}MB"
                    break
            
            log_info(f"文件上传: {file_info}", module=module_name)
            
            try:
                result = func(*args, **kwargs)
                log_info(f"文件上传成功: {file_info}", module=module_name)
                return result
            except Exception as e:
                log_error(
                    f"文件上传失败: {file_info} - {str(e)}",
                    module=module_name,
                    exc_info=True
                )
                raise
        return wrapper
    return decorator


def log_login_attempt(module_name: str = "auth"):
    """
    登录尝试日志装饰器
    记录登录失败时的IP和时间
    
    使用示例:
        @log_login_attempt()
        def authenticate(password, ...):
            ...
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            import time
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            try:
                result = func(*args, **kwargs)
                # 如果返回False表示登录失败
                if result is False:
                    log_warning(
                        f"登录失败 - 时间: {current_time}",
                        module=module_name
                    )
                return result
            except Exception as e:
                log_error(
                    f"登录异常 - 时间: {current_time} - {str(e)}",
                    module=module_name,
                    exc_info=True
                )
                raise
        return wrapper
    return decorator


# ==================== 快捷日志函数（带上下文） ====================

def log_duration_lock(limit_minutes: int, used_seconds: int):
    """
    记录时长锁定日志
    
    参数:
        limit_minutes: 限制时长（分钟）
        used_seconds: 已使用时长（秒）
    """
    used_minutes = used_seconds / 60
    log_info(
        f"时长锁定触发 - 限制: {limit_minutes}分钟, 已使用: {used_minutes:.1f}分钟",
        module="duration"
    )


def log_password_change(success: bool = True, reason: str = None):
    """
    记录密码修改日志
    
    参数:
        success: 是否成功
        reason: 失败原因
    """
    if success:
        log_info("家长密码修改成功", module="auth")
    else:
        log_warning(f"家长密码修改失败 - 原因: {reason}", module="auth")


# ==================== 日志查看工具 ====================

def get_recent_logs(lines: int = 50, level: str = None) -> list:
    """
    获取最近的日志记录
    
    参数:
        lines: 返回的日志行数
        level: 过滤的日志级别（DEBUG/INFO/WARNING/ERROR）
        
    返回:
        日志行列表
    """
    if not LOG_FILE.exists():
        return []
    
    try:
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            all_lines = f.readlines()
        
        # 过滤级别
        if level:
            all_lines = [line for line in all_lines if f"[{level}]" in line]
        
        # 返回最近的N行
        return all_lines[-lines:] if len(all_lines) > lines else all_lines
    except Exception as e:
        log_error(f"读取日志文件失败: {str(e)}", module="logger")
        return []


def clear_logs():
    """清空日志文件"""
    try:
        if LOG_FILE.exists():
            LOG_FILE.write_text("", encoding="utf-8")
            log_info("日志文件已清空", module="logger")
            return True
    except Exception as e:
        log_error(f"清空日志失败: {str(e)}", module="logger")
        return False


# ==================== 初始化检查 ====================

def init_logger():
    """初始化日志系统"""
    try:
        _ensure_log_dir()
        log_info("=" * 50, module="system")
        log_info("童言稚语播放器日志系统启动", module="system")
        log_info(f"日志文件路径: {LOG_FILE}", module="system")
        log_info("=" * 50, module="system")
    except Exception:
        # 云环境日志初始化失败，静默忽略
        pass


# 模块导入时自动初始化
init_logger()
