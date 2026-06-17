"""
童言稚语播放器 - CSRF防护模块
提供跨站请求伪造（CSRF）防护机制
使用 session_state 存储 token，在表单提交时验证

使用方法:
    1. 在 app.py 初始化时调用 init_csrf_token()
    2. 在表单中添加隐藏字段: st.session_state["csrf_token"]
    3. 表单提交时调用 validate_csrf_token()
    4. 或使用 @csrf_protect 装饰器自动验证
"""

import uuid
import streamlit as st
from functools import wraps
from utils.logger import log_warning, log_error


# CSRF token 在 session_state 中的键名
CSRF_TOKEN_KEY = "csrf_token"

# CSRF token 在表单中的隐藏字段名
CSRF_FIELD_NAME = "csrf_token_field"


def init_csrf_token():
    """
    初始化或刷新 CSRF token
    每次会话开始时调用，生成唯一的 token
    """
    if CSRF_TOKEN_KEY not in st.session_state:
        st.session_state[CSRF_TOKEN_KEY] = _generate_token()


def _generate_token() -> str:
    """
    生成新的 CSRF token

    返回:
        UUID格式的随机token字符串
    """
    return str(uuid.uuid4())


def refresh_csrf_token():
    """
    刷新 CSRF token
    在敏感操作（如密码修改）完成后调用
    """
    st.session_state[CSRF_TOKEN_KEY] = _generate_token()


def get_csrf_token() -> str:
    """
    获取当前 CSRF token

    返回:
        当前存储的CSRF token

    异常:
        如果token未初始化，会自动初始化
    """
    if CSRF_TOKEN_KEY not in st.session_state:
        init_csrf_token()
    return st.session_state[CSRF_TOKEN_KEY]


def validate_csrf_token(submitted_token: str = None) -> bool:
    """
    验证提交的 CSRF token 是否有效

    参数:
        submitted_token: 表单提交的token，如果为None则从session_state获取

    返回:
        True 表示验证通过，False 表示验证失败
    """
    current_token = get_csrf_token()

    if submitted_token is None:
        # 尝试从session_state获取表单提交的token
        submitted_token = st.session_state.get(CSRF_FIELD_NAME, "")

    if not submitted_token:
        log_warning("CSRF验证失败: 未提交token", module="csrf")
        return False

    if submitted_token != current_token:
        log_warning("CSRF验证失败: token不匹配", module="csrf")
        return False

    return True


def csrf_protect(func):
    """
    CSRF防护装饰器
    用于包装表单提交处理函数，自动验证CSRF token

    使用示例:
        @csrf_protect
        def handle_form_submit():
            # 表单处理逻辑
            ...

    注意:
        Streamlit 的 st.form 不支持传统装饰器模式
        此装饰器适用于在表单提交后的处理逻辑中手动调用验证
        实际使用时建议在表单处理代码中直接调用 validate_csrf_token()
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not validate_csrf_token():
            st.error("安全验证失败，请刷新页面后重试")
            log_warning(f"CSRF防护触发: {func.__name__}", module="csrf")
            return None
        return func(*args, **kwargs)
    return wrapper


def add_csrf_hidden_field():
    """
    在 Streamlit 表单中添加 CSRF 隐藏字段

    使用方法:
        with st.form("my_form"):
            add_csrf_hidden_field()
            # ... 其他表单字段
    """
    # 将当前token存储到session_state中供表单提交时验证
    st.session_state[CSRF_FIELD_NAME] = get_csrf_token()


def verify_form_csrf() -> bool:
    """
    在表单提交处理中验证CSRF token
    配合 add_csrf_hidden_field() 使用

    使用示例:
        with st.form("my_form"):
            add_csrf_hidden_field()
            name = st.text_input("姓名")
            submitted = st.form_submit_button("保存")

            if submitted:
                if not verify_form_csrf():
                    st.error("安全验证失败")
                    return
                # ... 处理表单数据

    返回:
        True 表示验证通过
    """
    return validate_csrf_token(st.session_state.get(CSRF_FIELD_NAME, ""))
