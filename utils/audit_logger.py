"""
童言稚语播放器 - 审计日志系统
独立于错误日志的安全审计日志系统
记录所有安全相关事件，支持异步写入和查询

版本: v1.5.4
"""

import os
import json
import threading
import queue
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Optional, Any
from enum import Enum

# ==================== 审计日志配置 ====================
# 审计日志文件路径
AUDIT_LOG_DIR = Path(__file__).parent.parent / "assets" / "logs"
AUDIT_LOG_FILE = AUDIT_LOG_DIR / "audit.log"

# 日志格式分隔符
LOG_SEPARATOR = " | "

# 异步写入队列大小
MAX_QUEUE_SIZE = 1000

# 批量写入阈值
BATCH_SIZE = 10

# 刷新间隔（秒）
FLUSH_INTERVAL = 5


class AuditEventType(Enum):
    """审计事件类型枚举"""
    LOGIN_SUCCESS = "登录成功"
    LOGIN_FAIL = "登录失败"
    PASSWORD_CHANGE = "密码修改"
    PASSWORD_RESET = "密码重置"
    DATA_EXPORT = "数据导出"
    DATA_DELETE = "数据删除"
    DURATION_LIMIT_CHANGE = "时长限制修改"


# ==================== 异步写入队列 ====================
class AuditLogWriter:
    """
    审计日志异步写入器
    使用后台线程批量写入日志，避免阻塞主线程
    """
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if hasattr(self, '_initialized'):
            return
        self._initialized = True
        
        # 确保日志目录存在（云环境可能不可写）
        try:
            AUDIT_LOG_DIR.mkdir(parents=True, exist_ok=True)
        except (OSError, PermissionError):
            pass
        
        # 写入队列
        self._queue = queue.Queue(maxsize=MAX_QUEUE_SIZE)
        
        # 后台线程
        self._thread = threading.Thread(target=self._worker, daemon=True)
        self._thread.start()
        
        # 缓冲区（用于批量写入）
        self._buffer = []
        self._buffer_lock = threading.Lock()
        
        # 最后刷新时间
        self._last_flush = datetime.now()
    
    def _worker(self):
        """
        后台工作线程
        从队列中取出日志并批量写入文件
        """
        while True:
            try:
                # 等待日志条目，超时后检查是否需要刷新缓冲区
                log_entry = self._queue.get(timeout=FLUSH_INTERVAL)
                
                with self._buffer_lock:
                    self._buffer.append(log_entry)
                    
                    # 达到批量阈值时写入
                    if len(self._buffer) >= BATCH_SIZE:
                        self._flush_buffer()
            except queue.Empty:
                # 超时检查：刷新缓冲区
                with self._buffer_lock:
                    if self._buffer:
                        self._flush_buffer()
    
    def _flush_buffer(self):
        """
        将缓冲区中的日志写入文件
        必须在持有 _buffer_lock 时调用
        """
        if not self._buffer:
            return
        
        try:
            with open(AUDIT_LOG_FILE, "a", encoding="utf-8") as f:
                for entry in self._buffer:
                    f.write(entry + "\n")
            self._buffer.clear()
            self._last_flush = datetime.now()
        except Exception as e:
            # 审计日志写入失败，记录到标准错误
            print(f"[审计日志错误] 写入失败: {e}", flush=True)
    
    def write(self, log_entry: str):
        """
        将日志条目放入写入队列
        
        参数:
            log_entry: 格式化的日志条目字符串
        """
        try:
            self._queue.put(log_entry, block=False)
        except queue.Full:
            # 队列满时，直接丢弃（避免阻塞主线程）
            print(f"[审计日志警告] 写入队列已满，丢弃日志", flush=True)
    
    def flush(self):
        """
        强制刷新缓冲区
        在应用退出前调用以确保所有日志已写入
        """
        with self._buffer_lock:
            self._flush_buffer()
        # 等待队列中的条目被处理
        self._queue.join()


# 全局写入器实例
_audit_writer = AuditLogWriter()


# ==================== 获取客户端IP ====================
def _get_client_ip() -> str:
    """
    获取客户端IP地址
    优先从Streamlit请求头中获取
    
    返回:
        IP地址字符串，获取失败返回 "unknown"
    """
    try:
        import streamlit as st
        # 尝试从Streamlit的上下文获取请求信息
        ctx = st.runtime.get_instance()._get_session_info(
            st.runtime.scriptrunner.get_script_run_ctx().session_id
        )
        if ctx and ctx.request:
            # 获取真实IP（考虑代理）
            headers = ctx.request.headers
            forwarded = headers.get("X-Forwarded-For")
            if forwarded:
                return forwarded.split(",")[0].strip()
            real_ip = headers.get("X-Real-Ip")
            if real_ip:
                return real_ip
            return ctx.request.remote_ip or "unknown"
    except Exception:
        pass
    return "unknown"


# ==================== 核心审计日志函数 ====================
def log_audit_event(
    event_type: AuditEventType,
    user: str = "system",
    details: str = "",
    ip: str = None,
) -> str:
    """
    记录审计日志事件
    
    参数:
        event_type: 事件类型（AuditEventType枚举）
        user: 操作用户名/标识
        details: 事件详情
        ip: IP地址，None时自动获取
    
    返回:
        生成的日志条目字符串
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ip_address = ip if ip is not None else _get_client_ip()
    
    # 格式: 时间 | 事件类型 | 用户 | 详情 | IP地址
    log_entry = (
        f"{timestamp}{LOG_SEPARATOR}"
        f"{event_type.value}{LOG_SEPARATOR}"
        f"{user}{LOG_SEPARATOR}"
        f"{details}{LOG_SEPARATOR}"
        f"{ip_address}"
    )
    
    # 异步写入
    _audit_writer.write(log_entry)
    
    return log_entry


# ==================== 便捷函数 ====================
def log_login_success(user: str = "家长", ip: str = None):
    """记录登录成功事件"""
    return log_audit_event(
        AuditEventType.LOGIN_SUCCESS,
        user=user,
        details="家长专区登录成功",
        ip=ip,
    )


def log_login_fail(user: str = "家长", reason: str = "密码错误", ip: str = None):
    """记录登录失败事件"""
    return log_audit_event(
        AuditEventType.LOGIN_FAIL,
        user=user,
        details=f"登录失败 - {reason}",
        ip=ip,
    )


def log_password_change(user: str = "家长", ip: str = None):
    """记录密码修改事件"""
    return log_audit_event(
        AuditEventType.PASSWORD_CHANGE,
        user=user,
        details="家长密码已修改",
        ip=ip,
    )


def log_password_reset(user: str = "家长", method: str = "幼儿信息验证", ip: str = None):
    """记录密码重置事件"""
    return log_audit_event(
        AuditEventType.PASSWORD_RESET,
        user=user,
        details=f"密码重置 - 验证方式: {method}",
        ip=ip,
    )


def log_data_export(user: str = "家长", export_type: str = "学习记录", ip: str = None):
    """记录数据导出事件"""
    return log_audit_event(
        AuditEventType.DATA_EXPORT,
        user=user,
        details=f"导出数据 - 类型: {export_type}",
        ip=ip,
    )


def log_data_delete(user: str = "家长", delete_type: str = "学习记录", ip: str = None):
    """记录数据删除事件"""
    return log_audit_event(
        AuditEventType.DATA_DELETE,
        user=user,
        details=f"删除数据 - 类型: {delete_type}",
        ip=ip,
    )


def log_duration_limit_change(
    user: str = "家长",
    old_value: int = None,
    new_value: int = None,
    ip: str = None,
):
    """记录时长限制修改事件"""
    details = "修改时长限制"
    if old_value is not None and new_value is not None:
        details = f"时长限制修改: {old_value}分钟 -> {new_value}分钟"
    return log_audit_event(
        AuditEventType.DURATION_LIMIT_CHANGE,
        user=user,
        details=details,
        ip=ip,
    )


# ==================== 日志查询接口 ====================
def query_audit_logs(
    start_time: datetime = None,
    end_time: datetime = None,
    event_type: AuditEventType = None,
    user: str = None,
    limit: int = 100,
) -> List[Dict[str, Any]]:
    """
    查询审计日志
    
    参数:
        start_time: 开始时间，None表示不限制
        end_time: 结束时间，None表示不限制
        event_type: 事件类型过滤，None表示全部
        user: 用户过滤，None表示全部
        limit: 返回最大条数
    
    返回:
        日志条目字典列表，每项包含:
        - timestamp: 时间字符串
        - event_type: 事件类型
        - user: 用户
        - details: 详情
        - ip: IP地址
    """
    if not AUDIT_LOG_FILE.exists():
        return []
    
    results = []
    
    try:
        with open(AUDIT_LOG_FILE, "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        # 倒序遍历（最新的在前）
        for line in reversed(lines):
            line = line.strip()
            if not line:
                continue
            
            parts = line.split(LOG_SEPARATOR)
            if len(parts) < 5:
                continue
            
            log_timestamp_str = parts[0]
            log_event_type = parts[1]
            log_user = parts[2]
            log_details = parts[3]
            log_ip = parts[4] if len(parts) > 4 else ""
            
            # 解析时间
            try:
                log_time = datetime.strptime(log_timestamp_str, "%Y-%m-%d %H:%M:%S")
            except ValueError:
                continue
            
            # 时间范围过滤
            if start_time and log_time < start_time:
                continue
            if end_time and log_time > end_time:
                continue
            
            # 事件类型过滤
            if event_type and log_event_type != event_type.value:
                continue
            
            # 用户过滤
            if user and log_user != user:
                continue
            
            results.append({
                "timestamp": log_timestamp_str,
                "event_type": log_event_type,
                "user": log_user,
                "details": log_details,
                "ip": log_ip,
            })
            
            if len(results) >= limit:
                break
    
    except Exception as e:
        print(f"[审计日志错误] 查询失败: {e}", flush=True)
    
    return results


def get_audit_log_summary(days: int = 7) -> Dict[str, Any]:
    """
    获取审计日志汇总统计
    
    参数:
        days: 统计最近N天的数据
    
    返回:
        汇总信息字典
    """
    end_time = datetime.now()
    start_time = end_time - timedelta(days=days)
    
    logs = query_audit_logs(start_time=start_time, end_time=end_time, limit=10000)
    
    # 统计各类型事件数量
    event_counts = {}
    for log in logs:
        et = log["event_type"]
        event_counts[et] = event_counts.get(et, 0) + 1
    
    # 统计登录失败次数
    login_fails = sum(1 for log in logs if log["event_type"] == AuditEventType.LOGIN_FAIL.value)
    
    return {
        "total_events": len(logs),
        "event_counts": event_counts,
        "login_fail_count": login_fails,
        "date_range": f"{start_time.strftime('%Y-%m-%d')} ~ {end_time.strftime('%Y-%m-%d')}",
    }


def clear_audit_logs() -> bool:
    """
    清空审计日志文件
    
    返回:
        是否成功
    """
    try:
        if AUDIT_LOG_FILE.exists():
            # 先强制刷新待写入的日志
            _audit_writer.flush()
            AUDIT_LOG_FILE.write_text("", encoding="utf-8")
        return True
    except Exception as e:
        print(f"[审计日志错误] 清空失败: {e}", flush=True)
        return False


# ==================== 初始化检查 ====================
def init_audit_logger():
    """初始化审计日志系统"""
    try:
        AUDIT_LOG_DIR.mkdir(parents=True, exist_ok=True)
    except (OSError, PermissionError):
        # 云环境目录不可写，静默忽略
        pass
    
    try:
        # 写入系统启动标记
        log_audit_event(
            AuditEventType.LOGIN_SUCCESS,
            user="system",
            details="审计日志系统初始化完成",
        )
        
        # 强制刷新确保初始化日志写入
        _audit_writer.flush()
    except Exception:
        # 日志写入失败，静默忽略
        pass


# 模块导入时自动初始化
init_audit_logger()
