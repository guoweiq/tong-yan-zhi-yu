"""
童言稚语播放器 - 集中CSS样式管理
将所有模块中重复使用的CSS样式集中到此文件
在 app.py 中统一注入，各模块不再使用 unsafe_allow_html 注入CSS
保持温馨卡通风格的一致性
"""


def get_cartoon_css():
    """
    返回温馨卡通风格的全局CSS样式
    包含：全局字体、背景、侧边栏、标题、按钮、卡片、表单等
    """
    return """
    <style>
    /* 全局字体和背景 */
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@400;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Noto Sans SC', 'Microsoft YaHei', sans-serif;
    }

    .stApp {
        background: linear-gradient(135deg, #FFF8DC 0%, #FFE4E1 50%, #E0FFFF 100%);
    }

    /* 侧边栏样式 */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #FFE4E1 0%, #FFF8DC 100%) !important;
        border-right: 3px solid #FFB6C1;
    }

    [data-testid="stSidebar"] .stRadio > label {
        font-size: 18px !important;
        font-weight: 700 !important;
        padding: 12px 16px !important;
        border-radius: 20px !important;
        margin: 6px 0 !important;
        background-color: rgba(255, 255, 255, 0.7) !important;
        transition: all 0.3s ease !important;
    }

    [data-testid="stSidebar"] .stRadio > label:hover {
        background-color: #FFE4E1 !important;
        transform: scale(1.02);
    }

    /* 标题样式 */
    h1 {
        font-size: 32px !important;
        color: #FF6B6B !important;
        text-shadow: 2px 2px 4px rgba(255, 182, 193, 0.5);
        font-weight: 700 !important;
    }

    h2 {
        font-size: 28px !important;
        color: #4ECDC4 !important;
        font-weight: 700 !important;
    }

    h3 {
        font-size: 24px !important;
        color: #FF9F43 !important;
        font-weight: 700 !important;
    }

    /* 正文 */
    p, span, div {
        font-size: 18px !important;
        line-height: 1.8 !important;
    }
    """


def get_button_css():
    """
    返回按钮组件CSS样式
    包含：大圆角按钮、悬停效果、主按钮渐变
    """
    return """
    <style>
    /* 按钮样式 - 大圆角 */
    .stButton > button {
        border-radius: 20px !important;
        font-size: 18px !important;
        font-weight: 700 !important;
        padding: 12px 28px !important;
        min-height: 50px !important;
        border: 3px solid transparent !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 8px rgba(0,0,0,0.1) !important;
    }

    .stButton > button:hover {
        transform: translateY(-2px) scale(1.05) !important;
        box-shadow: 0 6px 12px rgba(0,0,0,0.15) !important;
    }

    .stButton > button:active {
        transform: translateY(0) scale(0.98) !important;
    }

    /* 主按钮 */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #FF6B6B, #FF8E8E) !important;
        color: white !important;
    }

    /* 表单提交按钮 */
    .stFormSubmitButton > button {
        border-radius: 20px !important;
        font-size: 20px !important;
        font-weight: 700 !important;
        padding: 14px 32px !important;
        background: linear-gradient(135deg, #4ECDC4, #6EE7DE) !important;
        color: white !important;
        border: none !important;
        width: 100% !important;
    }
    """


def get_card_css():
    """
    返回卡片容器CSS样式
    包含：卡片边框、背景、阴影、悬停效果
    """
    return """
    <style>
    /* 卡片容器 */
    [data-testid="stVerticalBlock"] > [data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 20px !important;
        border: 3px solid #FFE4E1 !important;
        background: rgba(255, 255, 255, 0.85) !important;
        box-shadow: 0 6px 16px rgba(255, 182, 193, 0.3) !important;
        padding: 20px !important;
        margin: 12px 0 !important;
        transition: all 0.3s ease !important;
    }

    [data-testid="stVerticalBlock"] > [data-testid="stVerticalBlockBorderWrapper"]:hover {
        box-shadow: 0 8px 24px rgba(255, 182, 193, 0.5) !important;
        transform: translateY(-2px);
    }
    """


def get_form_css():
    """
    返回表单组件CSS样式
    包含：选择框、输入框、文本域、数字输入、文件上传、日期选择
    """
    return """
    <style>
    /* 选择框 */
    .stSelectbox > div > div {
        border-radius: 20px !important;
        border: 3px solid #FFE4E1 !important;
        font-size: 18px !important;
        background-color: rgba(255, 255, 255, 0.9) !important;
    }

    /* 输入框 */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea {
        border-radius: 20px !important;
        border: 3px solid #FFE4E1 !important;
        font-size: 18px !important;
        padding: 12px 18px !important;
        background-color: rgba(255, 255, 255, 0.9) !important;
    }

    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: #FF6B6B !important;
        box-shadow: 0 0 0 3px rgba(255, 107, 107, 0.2) !important;
    }

    /* 数字输入 */
    .stNumberInput > div > div > input {
        border-radius: 20px !important;
        border: 3px solid #FFE4E1 !important;
        font-size: 18px !important;
    }

    /* 文件上传 */
    .stFileUploader > div > div {
        border-radius: 20px !important;
        border: 3px dashed #FFE4E1 !important;
        background-color: rgba(255, 248, 220, 0.5) !important;
        font-size: 18px !important;
    }

    /* 日期选择 */
    .stDateInput > div > div > input {
        border-radius: 20px !important;
        border: 3px solid #FFE4E1 !important;
        font-size: 18px !important;
    }
    """


def get_alert_css():
    """
    返回信息提示框CSS样式
    包含：成功、警告、信息、错误提示框
    """
    return """
    <style>
    /* 信息提示框 */
    .stAlert {
        border-radius: 20px !important;
        font-size: 18px !important;
        padding: 16px 20px !important;
        border: 3px solid !important;
    }

    .stAlert[data-baseweb="notification"] {
        border-radius: 20px !important;
    }

    /* 成功提示 */
    .stSuccess {
        background-color: rgba(144, 238, 144, 0.3) !important;
        border-color: #90EE90 !important;
    }

    /* 警告提示 */
    .stWarning {
        background-color: rgba(255, 248, 220, 0.5) !important;
        border-color: #FFD700 !important;
    }

    /* 信息提示 */
    .stInfo {
        background-color: rgba(224, 255, 255, 0.5) !important;
        border-color: #87CEEB !important;
    }

    /* 错误提示 */
    .stError {
        background-color: rgba(255, 228, 225, 0.5) !important;
        border-color: #FF6B6B !important;
    }
    """


def get_misc_css():
    """
    返回其他组件CSS样式
    包含：标签、分割线、表格、音频、图片、展开器、指标、柱状图、页脚、滚动条等
    """
    return """
    <style>
    /* 标签 */
    .stMarkdown span[data-testid="stBadge"] {
        border-radius: 20px !important;
        font-size: 16px !important;
        padding: 6px 14px !important;
    }

    /* 分割线 */
    hr {
        border: 2px solid #FFE4E1 !important;
        border-radius: 2px !important;
        margin: 24px 0 !important;
    }

    /* 表格 */
    .stDataFrame {
        border-radius: 20px !important;
        overflow: hidden !important;
        border: 3px solid #FFE4E1 !important;
    }

    .stDataFrame th {
        background-color: #FFE4E1 !important;
        font-size: 18px !important;
        font-weight: 700 !important;
        padding: 12px !important;
    }

    .stDataFrame td {
        font-size: 16px !important;
        padding: 10px !important;
    }

    /* 音频播放器 */
    audio {
        border-radius: 20px !important;
        width: 100% !important;
    }

    /* 图片 */
    .stImage > img {
        border-radius: 20px !important;
        border: 3px solid #FFE4E1 !important;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1) !important;
    }

    /* 展开器 */
    .stExpander {
        border-radius: 20px !important;
        border: 3px solid #FFE4E1 !important;
        background-color: rgba(255, 255, 255, 0.8) !important;
    }

    .stExpander > div:first-child {
        border-radius: 20px 20px 0 0 !important;
        font-size: 18px !important;
        font-weight: 700 !important;
        padding: 12px 16px !important;
    }

    /* 指标卡片 */
    [data-testid="stMetricValue"] {
        font-size: 36px !important;
        font-weight: 700 !important;
        color: #FF6B6B !important;
    }

    [data-testid="stMetricLabel"] {
        font-size: 18px !important;
        font-weight: 700 !important;
    }

    /* 柱状图容器 */
    .stBarChart {
        border-radius: 20px !important;
        border: 3px solid #FFE4E1 !important;
        padding: 16px !important;
        background-color: rgba(255, 255, 255, 0.8) !important;
    }

    /* 页脚 */
    footer {
        font-size: 16px !important;
        color: #888 !important;
        text-align: center !important;
    }

    /* 自定义滚动条 */
    ::-webkit-scrollbar {
        width: 12px;
    }

    ::-webkit-scrollbar-track {
        background: #FFF8DC;
        border-radius: 10px;
    }

    ::-webkit-scrollbar-thumb {
        background: #FFB6C1;
        border-radius: 10px;
        border: 3px solid #FFF8DC;
    }

    ::-webkit-scrollbar-thumb:hover {
        background: #FF6B6B;
    }

    /* 大点击区域适配 */
    .stRadio > div[role="radiogroup"] > label {
        padding: 10px 16px !important;
        font-size: 18px !important;
    }

    /* 复选框 */
    .stCheckbox > label {
        font-size: 18px !important;
        padding: 8px 0 !important;
    }

    /* 滑块 */
    .stSlider > div > div > div {
        border-radius: 20px !important;
    }

    /* 胶囊标签 */
    span[data-baseweb="tag"] {
        border-radius: 20px !important;
        font-size: 16px !important;
        padding: 6px 14px !important;
    }

    /* Toast消息样式增强 */
    [data-testid="stToast"] {
        border-radius: 16px !important;
        font-size: 16px !important;
        font-weight: 700 !important;
    }
    """


def get_lock_screen_css():
    """
    返回锁屏界面专用CSS样式
    包含：全屏遮罩、锁屏内容区、进度条、加载动画
    """
    return """
    <style>
    /* 锁屏界面样式 */
    .time-lock-overlay {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: linear-gradient(135deg, #FFF8DC 0%, #FFE4E1 50%, #E0FFFF 100%);
        z-index: 9999;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        text-align: center;
        padding: 40px;
    }

    .time-lock-content {
        background: rgba(255, 255, 255, 0.95);
        border-radius: 30px;
        border: 4px solid #FF6B6B;
        padding: 60px;
        box-shadow: 0 12px 40px rgba(255, 107, 107, 0.3);
        max-width: 600px;
        width: 90%;
    }

    .time-lock-title {
        font-size: 42px !important;
        color: #FF6B6B !important;
        font-weight: 700 !important;
        margin-bottom: 20px;
    }

    .time-lock-message {
        font-size: 24px !important;
        color: #666 !important;
        margin-bottom: 30px;
    }

    .time-lock-duration {
        font-size: 36px !important;
        color: #4ECDC4 !important;
        font-weight: 700 !important;
        margin-bottom: 30px;
    }

    /* 进度条样式 */
    .duration-progress-container {
        background: rgba(255, 255, 255, 0.8);
        border-radius: 16px;
        padding: 12px;
        border: 2px solid #FFE4E1;
        margin: 8px 0;
    }

    .duration-progress-bar {
        height: 20px;
        background: #FFE4E1;
        border-radius: 10px;
        overflow: hidden;
    }

    .duration-progress-fill {
        height: 100%;
        border-radius: 10px;
        transition: width 0.5s ease;
    }

    .duration-progress-text {
        font-size: 14px !important;
        color: #666;
        text-align: center;
        margin-top: 6px;
    }

    /* 加载动画样式 */
    .loading-spinner {
        text-align: center;
        padding: 40px;
    }

    .loading-spinner-text {
        font-size: 20px !important;
        color: #FF6B6B !important;
        font-weight: 700 !important;
        margin-top: 16px;
    }
    """


def get_error_page_css():
    """
    返回错误页面专用CSS样式
    温馨卡通风格的错误展示页面
    """
    return """
    <style>
    /* 错误页面样式 */
    .error-page-overlay {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: linear-gradient(135deg, #FFF8DC 0%, #FFE4E1 50%, #E0FFFF 100%);
        z-index: 9999;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        text-align: center;
        padding: 40px;
    }

    .error-page-content {
        background: rgba(255, 255, 255, 0.95);
        border-radius: 30px;
        border: 4px solid #FF6B6B;
        padding: 60px;
        box-shadow: 0 12px 40px rgba(255, 107, 107, 0.3);
        max-width: 600px;
        width: 90%;
    }

    .error-page-icon {
        font-size: 80px;
        margin-bottom: 20px;
    }

    .error-page-title {
        font-size: 32px !important;
        color: #FF6B6B !important;
        font-weight: 700 !important;
        margin-bottom: 16px;
    }

    .error-page-message {
        font-size: 18px !important;
        color: #666 !important;
        margin-bottom: 24px;
        line-height: 1.8;
    }
    </style>
    """


def get_all_css():
    """
    返回所有CSS样式的组合
    在 app.py 中调用一次即可注入全部样式

    返回:
        组合后的完整CSS字符串
    """
    css_parts = [
        get_cartoon_css(),
        get_button_css(),
        get_card_css(),
        get_form_css(),
        get_alert_css(),
        get_misc_css(),
        get_lock_screen_css(),
        get_error_page_css(),
    ]
    return "\n".join(css_parts)
