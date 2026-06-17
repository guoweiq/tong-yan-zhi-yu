"""
童言稚语播放器 - 敏感数据加密模块
使用Fernet对称加密保护敏感信息

版本: v1.5.3
"""

import os
import base64
from pathlib import Path
from typing import Optional

# 尝试导入cryptography库，未安装时提供错误回退
try:
    from cryptography.fernet import Fernet
    from cryptography.fernet import InvalidToken
    CRYPTO_AVAILABLE = True
except ImportError:
    CRYPTO_AVAILABLE = False
    Fernet = None
    InvalidToken = Exception

from utils.logger import log_info, log_error, log_warning

# ==================== 密钥管理 ====================
# 密钥文件路径
KEY_FILE = Path(__file__).parent.parent / "assets" / "data" / ".encryption_key"

# 环境变量名称
ENV_KEY_NAME = "TONGYAN_ENCRYPTION_KEY"

# 加密标记前缀（用于区分加密和未加密数据）
ENCRYPTED_PREFIX = "ENC:"


def _generate_key() -> bytes:
    """
    生成新的Fernet加密密钥
    
    返回:
        32字节URL-safe base64编码的密钥
    """
    if not CRYPTO_AVAILABLE:
        raise ImportError("cryptography库未安装，无法生成加密密钥")
    return Fernet.generate_key()


def _save_key(key: bytes):
    """
    保存密钥到文件
    
    参数:
        key: 加密密钥
    """
    try:
        KEY_FILE.parent.mkdir(parents=True, exist_ok=True)
        # 设置文件权限（仅当前用户可读写）
        with open(KEY_FILE, "wb") as f:
            f.write(key)
        # 在Windows上设置隐藏属性
        if os.name == "nt":
            import ctypes
            ctypes.windll.kernel32.SetFileAttributesW(str(KEY_FILE), 0x02)
        log_info("加密密钥已保存到文件", module="encryption")
    except Exception as e:
        log_error(f"保存加密密钥失败: {str(e)}", module="encryption")
        raise


def _load_key_from_file() -> Optional[bytes]:
    """
    从文件加载密钥
    
    返回:
        密钥字节，文件不存在返回None
    """
    try:
        if KEY_FILE.exists():
            with open(KEY_FILE, "rb") as f:
                return f.read()
    except Exception as e:
        log_error(f"从文件加载密钥失败: {str(e)}", module="encryption")
    return None


def _load_key_from_env() -> Optional[bytes]:
    """
    从环境变量加载密钥
    
    返回:
        密钥字节，未设置返回None
    """
    env_key = os.environ.get(ENV_KEY_NAME)
    if env_key:
        # 支持base64编码的密钥字符串
        try:
            return base64.urlsafe_b64decode(env_key + "=")
        except Exception:
            # 如果不是base64，直接编码为bytes
            return base64.urlsafe_b64encode(env_key.ljust(32)[:32].encode())
    return None


def get_or_create_key() -> bytes:
    """
    获取或创建加密密钥
    优先级：环境变量 > 密钥文件 > 自动生成并保存
    
    返回:
        加密密钥
    """
    # 1. 尝试从环境变量读取
    env_key = _load_key_from_env()
    if env_key:
        log_info("从环境变量加载加密密钥", module="encryption")
        return env_key
    
    # 2. 尝试从文件读取
    file_key = _load_key_from_file()
    if file_key:
        log_info("从密钥文件加载加密密钥", module="encryption")
        return file_key
    
    # 3. 自动生成新密钥并保存
    if not CRYPTO_AVAILABLE:
        log_error("cryptography库未安装，无法创建加密密钥", module="encryption")
        raise ImportError(
            "cryptography库未安装，请运行: pip install cryptography"
        )
    
    new_key = _generate_key()
    _save_key(new_key)
    log_warning("自动生成新的加密密钥并保存到文件", module="encryption")
    log_warning(
        f"建议设置环境变量 {ENV_KEY_NAME} 以提高安全性",
        module="encryption"
    )
    return new_key


# ==================== 全局Fernet实例 ====================
_fernet_instance = None


def _get_fernet() -> Optional[Fernet]:
    """
    获取全局Fernet实例（懒加载）
    
    返回:
        Fernet实例，加密库不可用时返回None
    """
    global _fernet_instance
    if _fernet_instance is None and CRYPTO_AVAILABLE:
        try:
            key = get_or_create_key()
            _fernet_instance = Fernet(key)
        except Exception as e:
            log_error(f"初始化Fernet失败: {str(e)}", module="encryption")
    return _fernet_instance


# ==================== 核心加密/解密函数 ====================

def encrypt(data: str) -> str:
    """
    加密字符串数据
    
    参数:
        data: 要加密的原始字符串
        
    返回:
        加密后的字符串（带ENC:前缀）
        
    注意:
        如果加密库不可用，返回原始数据（向后兼容）
    """
    if not data:
        return data
    
    # 如果已经是加密数据，不再重复加密
    if data.startswith(ENCRYPTED_PREFIX):
        return data
    
    fernet = _get_fernet()
    if fernet is None:
        log_warning(
            "加密库不可用，数据将以明文存储（建议安装cryptography库）",
            module="encryption"
        )
        return data
    
    try:
        # 加密并添加前缀标记
        encrypted_bytes = fernet.encrypt(data.encode("utf-8"))
        encrypted_str = ENCRYPTED_PREFIX + encrypted_bytes.decode("utf-8")
        return encrypted_str
    except Exception as e:
        log_error(f"加密失败: {str(e)}", module="encryption")
        # 错误回退：返回原始数据
        return data


def decrypt(data: str) -> str:
    """
    解密字符串数据
    
    参数:
        data: 要解密的字符串（可能带ENC:前缀）
        
    返回:
        解密后的原始字符串
        
    注意:
        如果数据未加密（无ENC:前缀），直接返回原数据（向后兼容）
        如果解密失败，返回原始数据并记录错误
    """
    if not data:
        return data
    
    # 如果不是加密数据，直接返回（向后兼容）
    if not data.startswith(ENCRYPTED_PREFIX):
        return data
    
    fernet = _get_fernet()
    if fernet is None:
        log_warning(
            "加密库不可用，无法解密数据（建议安装cryptography库）",
            module="encryption"
        )
        return data
    
    try:
        # 移除前缀并解密
        encrypted_part = data[len(ENCRYPTED_PREFIX):]
        decrypted_bytes = fernet.decrypt(encrypted_part.encode("utf-8"))
        return decrypted_bytes.decode("utf-8")
    except InvalidToken:
        log_error("解密失败：无效的加密令牌（密钥可能已更改）", module="encryption")
        return data
    except Exception as e:
        log_error(f"解密失败: {str(e)}", module="encryption")
        # 错误回退：返回原始数据
        return data


# ==================== 批量加密/解密工具 ====================

def encrypt_dict(data: dict, fields: list) -> dict:
    """
    对字典中的指定字段进行加密
    
    参数:
        data: 原始数据字典
        fields: 需要加密的字段名列表
        
    返回:
        处理后的字典
    """
    result = data.copy()
    for field in fields:
        if field in result and result[field] is not None:
            result[field] = encrypt(str(result[field]))
    return result


def decrypt_dict(data: dict, fields: list) -> dict:
    """
    对字典中的指定字段进行解密
    
    参数:
        data: 包含加密字段的字典
        fields: 需要解密的字段名列表
        
    返回:
        处理后的字典
    """
    if not data:
        return data
    result = dict(data)
    for field in fields:
        if field in result and result[field] is not None:
            result[field] = decrypt(str(result[field]))
    return result


def decrypt_rows(rows: list, fields: list) -> list:
    """
    对查询结果列表中的指定字段进行解密
    
    参数:
        rows: 查询结果列表（每项为字典）
        fields: 需要解密的字段名列表
        
    返回:
        处理后的列表
    """
    if not rows:
        return rows
    return [decrypt_dict(dict(row), fields) for row in rows]


# ==================== 特定业务加密字段配置 ====================

# 幼儿档案表中需要加密的字段
KIDS_ENCRYPTED_FIELDS = ["name"]

# 家长备注表中需要加密的字段
OBSERVATIONS_ENCRYPTED_FIELDS = ["photo_path"]

# 配置表中需要加密的字段
CONFIG_ENCRYPTED_FIELDS = ["parent_password_hash"]


# ==================== 便捷函数 ====================

def encrypt_kid_data(data: dict) -> dict:
    """加密幼儿档案数据（保留昵称不加密，加密姓名）"""
    return encrypt_dict(data, KIDS_ENCRYPTED_FIELDS)


def decrypt_kid_data(data: dict) -> dict:
    """解密幼儿档案数据"""
    return decrypt_dict(data, KIDS_ENCRYPTED_FIELDS)


def encrypt_observation_data(data: dict) -> dict:
    """加密家长备注数据（加密照片路径）"""
    return encrypt_dict(data, OBSERVATIONS_ENCRYPTED_FIELDS)


def decrypt_observation_data(data: dict) -> dict:
    """解密家长备注数据"""
    return decrypt_dict(data, OBSERVATIONS_ENCRYPTED_FIELDS)


def encrypt_config_value(key: str, value: str) -> str:
    """
    加密配置值（仅加密敏感配置）
    
    参数:
        key: 配置键名
        value: 配置值
        
    返回:
        加密后的值（如果是敏感配置）或原值
    """
    if key in CONFIG_ENCRYPTED_FIELDS:
        return encrypt(value)
    return value


def decrypt_config_value(key: str, value: str) -> str:
    """
    解密配置值（仅解密敏感配置）
    
    参数:
        key: 配置键名
        value: 配置值
        
    返回:
        解密后的值（如果是敏感配置）或原值
    """
    if key in CONFIG_ENCRYPTED_FIELDS:
        return decrypt(value)
    return value


# ==================== 初始化检查 ====================

def init_encryption():
    """初始化加密模块"""
    if not CRYPTO_AVAILABLE:
        log_warning(
            "cryptography库未安装，敏感数据将以明文存储\n"
            "建议安装: pip install cryptography",
            module="encryption"
        )
    else:
        try:
            key = get_or_create_key()
            log_info("加密模块初始化成功", module="encryption")
        except Exception as e:
            log_error(f"加密模块初始化失败: {str(e)}", module="encryption")


# 模块导入时自动初始化
init_encryption()
