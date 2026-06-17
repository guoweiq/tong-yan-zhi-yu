"""
童言稚语播放器 - 全局常量定义
集中管理所有模块中使用的文案、按钮文本、分类标签和错误信息
避免魔法字符串散落在各处，便于统一维护和国际化
"""

# ==================== UI文案常量 ====================

# 操作成功消息
MSG_SAVE_SUCCESS = "保存成功！"
MSG_DELETE_SUCCESS = "删除成功！"
MSG_UPLOAD_SUCCESS = "上传成功！"
MSG_PASSWORD_CHANGED = "密码修改成功！"
MSG_LOGIN_SUCCESS = "登录成功！"
MSG_ADD_SUCCESS = "添加成功！"
MSG_UPDATE_SUCCESS = "更新成功！"
MSG_RESET_SUCCESS = "密码已重置为 '0000'，请使用新密码登录并修改"
MSG_UNLOCK_SUCCESS = "解锁成功！已延长15分钟"

# 操作确认消息
MSG_DELETE_CONFIRM = "确认删除？此操作不可撤销。"
MSG_CLEAR_CONFIRM = "请输入 '确认删除' 以继续"

# 操作失败消息
MSG_LOGIN_FAIL = "密码错误，请重试。"
MSG_LOCKED = "账户已锁定，请15分钟后再试。"
MSG_LOCKED_DETAIL = "密码错误次数过多，账户已被锁定15分钟"

# 输入验证消息
MSG_NAME_REQUIRED = "姓名不能为空，请输入宝贝的姓名"
MSG_CONTENT_NAME_REQUIRED = "内容名称不能为空"
MSG_NOTE_REQUIRED = "备注内容不能为空"
MSG_FILE_REQUIRED = "请选择要上传的文件"
MSG_OLD_PASSWORD_REQUIRED = "请输入当前密码"
MSG_NEW_PASSWORD_REQUIRED = "新密码不能为空"
MSG_PASSWORD_TOO_SHORT = "新密码长度至少为4位"
MSG_PASSWORD_MISMATCH = "两次输入的新密码不一致"
MSG_OLD_PASSWORD_WRONG = "当前密码错误"
MSG_CONFIRM_TEXT_WRONG = "请输入正确的确认文字"
MSG_KID_NAME_MISMATCH = "幼儿姓名不匹配"
MSG_BIRTH_YEAR_MISMATCH = "出生年份不匹配"

# ==================== 按钮文案 ====================
BTN_SAVE = "保存"
BTN_DELETE = "删除"
BTN_CANCEL = "取消"
BTN_CONFIRM = "确认"
BTN_ADD = "添加"
BTN_EDIT = "编辑"
BTN_BACK = "返回"
BTN_UPLOAD = "上传"
BTN_CLOSE = "关闭"
BTN_REFRESH = "刷新页面"
BTN_START = "开始使用童言稚语播放器！"

# ==================== 分类标签 ====================
CAT_ANIMALS = "动物"
CAT_FRUITS = "水果"
CAT_COLORS = "颜色"
CAT_NUMBERS = "数字"
CAT_FAMILY = "家庭"
CAT_TRANSPORT = "交通工具"
CAT_DAILY = "日常用品"

# 儿歌分类
CAT_SONGS_CLASSIC = "经典儿歌"
CAT_SONGS_ENGLISH = "英文儿歌"
CAT_SONGS_BEDTIME = "睡前音乐"
CAT_SONGS_DANCE = "律动歌曲"

# 绘本分类
CAT_BOOKS_FAIRY = "童话故事"
CAT_BOOKS_SCIENCE = "科普绘本"
CAT_BOOKS_CLASSIC = "国学经典"
CAT_BOOKS_ENGLISH = "英文绘本"

# 主题分类
CAT_THEME_COGNITION = "启蒙认知"
CAT_THEME_LANGUAGE = "语言发展"
CAT_THEME_MATH = "数学思维"
CAT_THEME_ART = "艺术创造"
CAT_THEME_SCIENCE = "科学探索"

# ==================== 错误信息 ====================
ERR_FILE_TOO_LARGE = "文件大小超出限制"
ERR_FILE_TYPE_INVALID = "不支持的文件类型"
ERR_NO_KID_SELECTED = "请先选择一个幼儿"
ERR_DB_ERROR = "数据库操作失败"
ERR_KID_NOT_FOUND = "未找到该幼儿信息"
ERR_NO_KIDS = "暂无幼儿档案，请先添加宝贝信息！"
ERR_MAX_KIDS_REACHED = "已达到幼儿数量上限"

# ==================== 提示信息 ====================
TIP_SELECT_KID_FIRST = "未选择幼儿，请在「幼儿档案」中选择"
TIP_FIRST_ADD_KID = "首次使用请先在 \"幼儿档案\"中添加宝贝信息，以获得更好的个性化体验。"
TIP_NO_CONTENT = "该分类下暂无内容，试试其他分类吧！"
TIP_NO_RECORDS = "暂无学习记录，快去开始学习吧！"
TIP_NO_NOTES = "暂无备注记录，开始记录宝贝的成长吧！"
TIP_NO_UPLOADS = "暂无上传内容，上传第一个文件吧！"
TIP_NO_RECOMMENDATIONS = "暂无推荐内容，开始使用后会有更多个性化推荐！"
TIP_NO_AUDIT_LOGS = "暂无审计日志记录"
TIP_ADD_KID_FIRST = "请先添加幼儿档案"

# ==================== 加载状态文案 ====================
LOADING_DB = "🐰 正在加载数据..."
LOADING_UPLOAD = "📦 正在上传文件..."
LOADING_SAVE = "💾 正在保存..."
LOADING_SWITCH = "🚀 正在切换页面..."
LOADING_PROCESS = "✨ 正在处理..."
LOADING_DELETE = "🗑️ 正在删除..."
LOADING_SEARCH = "🔍 正在搜索..."
LOADING_EXPORT = "📤 正在导出..."
LOADING_KIDS = "🐰 正在加载幼儿档案..."
LOADING_KID_INFO = "🐰 正在加载幼儿信息..."
LOADING_AVATAR = "📦 正在保存头像..."
LOADING_ADDING = "💾 正在添加..."
LOADING_STATS = "🐰 统计中..."
LOADING_AUDIT = "🔍 正在查询审计日志..."
LOADING_VERIFY = "🔍 正在验证..."
LOADING_RESET_PWD = "🔑 正在重置密码..."
LOADING_CHANGE_PWD = "💾 正在修改密码..."
LOADING_CLEAR = "🗑️ 正在清空..."

# ==================== 表单标签 ====================
FORM_KID_NAME = "👶 姓名 *"
FORM_KID_NICKNAME = "💕 昵称"
FORM_KID_BIRTH_YEAR = "🎂 出生年份"
FORM_KID_AVATAR = "📷 上传头像"
FORM_NOTE_DATE = "📅 观察日期"
FORM_NOTE_TAGS = "🏷️ 标签（用逗号分隔）"
FORM_NOTE_CONTENT = "📝 备注内容"
FORM_NOTE_PHOTO = "📷 上传照片"
FORM_UPLOAD_NAME = "📝 内容名称 *"
FORM_UPLOAD_CATEGORY = "🏷️ 分类"
FORM_UPLOAD_FILE = "📁 选择文件"
FORM_OLD_PASSWORD = "🔑 当前密码"
FORM_NEW_PASSWORD = "🔐 新密码"
FORM_CONFIRM_PASSWORD = "🔐 确认新密码"
FORM_PARENT_PASSWORD = "🔑 请输入家长密码"

# ==================== 页面标题 ====================
PAGE_HOME = "🎵 欢迎来到童言稚语播放器"
PAGE_KIDS = "👶 幼儿档案"
PAGE_SONGS = "🎵 儿歌馆"
PAGE_BOOKS = "📚 有声绘本"
PAGE_WORDS = "🔤 单词卡"
PAGE_THEMES = "🎯 主题推荐"
PAGE_RECORDS = "📊 学习记录"
PAGE_NOTES = "📝 家长备注"
PAGE_UPLOAD = "📤 自定义上传"
PAGE_RECOMMEND = "🤖 智能推荐"
PAGE_PARENT = "👨‍👩‍👧‍👦 家长专区"

# ==================== 页面描述 ====================
DESC_KIDS = "💝 记录宝贝的成长信息，陪伴每一步成长"
DESC_SONGS = "🌈 丰富的中英文儿歌，陪伴孩子快乐成长"
DESC_BOOKS = "📖 精选绘本故事，开启阅读之旅"
DESC_WORDS = "🌟 图文结合的词汇学习，轻松认识世界"
DESC_THEMES = "🌟 根据宝贝年龄，推荐最适合的学习内容"
DESC_RECORDS = "📈 追踪学习进度，见证宝贝的成长足迹"
DESC_NOTES = "💝 记录宝贝的成长点滴，珍藏每一个美好瞬间"
DESC_UPLOAD = "📁 上传家庭专属内容，打造个性化学习资源"
DESC_RECOMMEND = "✨ 基于学习记录和幼儿特点的个性化推荐"
DESC_PARENT = "🔒 家长控制和管理功能"

# ==================== 导航菜单 ====================
NAV_HOME = "🏠 首页"
NAV_KIDS = "👶 幼儿档案"
NAV_SONGS = "🎵 儿歌馆"
NAV_BOOKS = "📚 有声绘本"
NAV_WORDS = "🔤 单词卡"
NAV_THEMES = "🎯 主题推荐"
NAV_RECORDS = "📊 学习记录"
NAV_NOTES = "📝 家长备注"
NAV_UPLOAD = "📤 自定义上传"
NAV_RECOMMEND = "🤖 智能推荐"
NAV_PARENT = "👨‍👩‍👧‍👦 家长专区"
