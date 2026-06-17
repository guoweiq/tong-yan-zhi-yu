# 童言稚语播放器 API 文档

> 版本: v1.5.4  
> 最后更新: 2024-06-08

---

## 目录

1. [项目概述](#1-项目概述)
2. [数据库表结构](#2-数据库表结构)
3. [DBManager 类 API](#3-dbmanager-类-api)
4. [工具函数 API](#4-工具函数-api)
5. [加密函数 API](#5-加密函数-api)
6. [日志函数 API](#6-日志函数-api)
7. [审计日志 API](#7-审计日志-api)
8. [配置项说明](#8-配置项说明)
9. [使用示例](#9-使用示例)
10. [错误码说明](#10-错误码说明)

---

## 1. 项目概述

**童言稚语播放器**是一款专为 0-6 岁幼儿设计的多媒体学习播放器，基于 Python + Streamlit 构建。

### 核心功能

| 功能模块 | 说明 |
|---------|------|
| 幼儿档案 | 管理幼儿基本信息、年龄计算 |
| 儿歌馆 | 中英文儿歌分类展示、歌词、音频播放 |
| 有声绘本 | 绘本分页阅读、中英文文本 |
| 单词卡 | 图文结合词汇学习、家长控制显示模式 |
| 主题推荐 | 按年龄智能推荐学习内容 |
| 学习记录 | 追踪学习进度和时长统计 |
| 家长备注 | 成长观察记录和照片上传 |
| 自定义上传 | 单文件/批量上传家庭专属内容 |
| 智能推荐 | 基于学习记录的个性化推荐 |
| 家长专区 | 时长限制、密码管理、审计日志 |

### 技术栈

- **前端**: Streamlit (Python Web UI)
- **数据库**: SQLite3
- **加密**: Fernet 对称加密 (cryptography)
- **日志**: Python logging + 自定义审计日志
- **版本**: Python 3.10+

---

## 2. 数据库表结构

### 2.1 kids（幼儿档案表）

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | 自增主键 |
| name | TEXT | NOT NULL | 幼儿姓名（加密存储） |
| nickname | TEXT | | 昵称 |
| birth_year | INTEGER | | 出生年份 |
| avatar | TEXT | | 头像文件路径 |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | 创建时间 |

### 2.2 learning_log（学习记录表）

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | 自增主键 |
| kid_id | INTEGER | NOT NULL, FK -> kids(id) | 幼儿ID |
| content_type | TEXT | NOT NULL | 内容类型 (songs/books/words) |
| content_id | INTEGER | NOT NULL | 内容ID |
| event_type | TEXT | NOT NULL | 事件类型 |
| timestamp | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | 记录时间 |
| duration | INTEGER | DEFAULT 0 | 时长（秒） |

### 2.3 observations（家长观察记录表）

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | 自增主键 |
| kid_id | INTEGER | NOT NULL, FK -> kids(id) | 幼儿ID |
| observation_date | DATE | NOT NULL | 观察日期 |
| note_text | TEXT | | 备注内容 |
| tags | TEXT | | 标签（逗号分隔） |
| photo_path | TEXT | | 照片路径（加密存储） |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | 创建时间 |

### 2.4 config（系统配置表）

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| key | TEXT | PRIMARY KEY | 配置键 |
| value | TEXT | NOT NULL | 配置值（敏感值加密） |

### 2.5 custom_content（自定义内容表）

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | 自增主键 |
| kid_id | INTEGER | FK -> kids(id) ON DELETE SET NULL | 关联幼儿ID |
| name | TEXT | NOT NULL | 内容名称 |
| file_type | TEXT | NOT NULL | 文件类型 (audio/image) |
| file_path | TEXT | NOT NULL | 文件路径 |
| category | TEXT | | 分类 |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | 创建时间 |

### 2.6 songs（儿歌表）

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | 自增主键 |
| title | TEXT | NOT NULL | 中文标题 |
| title_en | TEXT | | 英文标题 |
| lyrics | TEXT | | 中文歌词 |
| lyrics_en | TEXT | | 英文歌词 |
| audio_path | TEXT | | 音频文件路径 |
| category | TEXT | | 分类 |
| is_builtin | INTEGER | DEFAULT 1 | 是否内置 |

### 2.7 books（有声绘本表）

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | 自增主键 |
| title | TEXT | NOT NULL | 中文标题 |
| title_en | TEXT | | 英文标题 |
| pages | INTEGER | DEFAULT 0 | 页数 |
| category | TEXT | | 分类 |
| is_builtin | INTEGER | DEFAULT 1 | 是否内置 |

### 2.8 book_pages（绘本页面表）

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | 自增主键 |
| book_id | INTEGER | NOT NULL, FK -> books(id) | 绘本ID |
| page_num | INTEGER | NOT NULL | 页码 |
| image_path | TEXT | | 图片路径 |
| text_cn | TEXT | | 中文文本 |
| text_en | TEXT | | 英文文本 |
| audio_path | TEXT | | 音频路径 |

### 2.9 words（单词卡表）

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | 自增主键 |
| word | TEXT | NOT NULL | 中文单词 |
| word_en | TEXT | | 英文单词 |
| image_path | TEXT | | 图片路径 |
| audio_path | TEXT | | 音频路径 |
| category | TEXT | | 分类 |
| is_builtin | INTEGER | DEFAULT 1 | 是否内置 |

### 2.10 migrations（迁移记录表）

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | 自增主键 |
| version | TEXT | NOT NULL UNIQUE | 迁移版本号 |
| applied_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | 应用时间 |
| description | TEXT | | 迁移描述 |

---

## 3. DBManager 类 API

`DBManager` 是数据库管理核心类，采用单例模式。

### 3.1 初始化

```python
from database.db_manager import DBManager

db = DBManager()  # 单例模式，无需传入路径
```

### 3.2 通用 CRUD 方法

#### `insert(table: str, data: dict) -> int`

插入数据到指定表。

**参数:**
- `table`: 表名（白名单校验）
- `data`: 数据字典

**返回:** 新插入记录的自增ID

**示例:**
```python
db = DBManager()
new_id = db.insert("kids", {
    "name": "小明",
    "nickname": "明明",
    "birth_year": 2020,
})
```

#### `update(table: str, data: dict, where: str, where_params: tuple = ()) -> int`

更新数据。

**参数:**
- `table`: 表名
- `data`: 要更新的字段字典
- `where`: WHERE 条件字符串
- `where_params`: WHERE 条件参数

**返回:** 受影响的行数

**示例:**
```python
affected = db.update("kids", {"name": "小红"}, "id = ?", (1,))
```

#### `delete(table: str, where: str, where_params: tuple = ()) -> int`

删除数据。

**参数:**
- `table`: 表名
- `where`: WHERE 条件字符串
- `where_params`: WHERE 条件参数

**返回:** 受影响的行数

**示例:**
```python
affected = db.delete("kids", "id = ?", (1,))
```

#### `query(sql: str, params: tuple = ()) -> list[dict]`

执行查询，返回多条记录。

**参数:**
- `sql`: SQL 查询语句
- `params`: 查询参数

**返回:** 字典列表

**示例:**
```python
results = db.query("SELECT * FROM kids WHERE birth_year = ?", (2020,))
```

#### `query_one(sql: str, params: tuple = ()) -> dict | None`

执行查询，返回单条记录。

**参数:**
- `sql`: SQL 查询语句
- `params`: 查询参数

**返回:** 单条记录字典或 None

**示例:**
```python
kid = db.query_one("SELECT * FROM kids WHERE id = ?", (1,))
```

### 3.3 kids 表操作

| 方法 | 参数 | 返回 | 说明 |
|------|------|------|------|
| `add_kid(name, nickname, birth_year, avatar)` | 姓名, 昵称, 出生年份, 头像路径 | int | 添加幼儿 |
| `get_kid(kid_id)` | 幼儿ID | dict/None | 获取单个幼儿 |
| `get_all_kids()` | 无 | list[dict] | 获取所有幼儿 |
| `update_kid(kid_id, data)` | ID, 数据字典 | int | 更新幼儿 |
| `delete_kid(kid_id)` | 幼儿ID | int | 删除幼儿 |

### 3.4 learning_log 表操作

| 方法 | 参数 | 返回 | 说明 |
|------|------|------|------|
| `add_learning_log(kid_id, content_type, content_id, event_type, duration)` | 幼儿ID, 类型, 内容ID, 事件, 时长 | int | 添加记录 |
| `get_learning_logs(kid_id, content_type, limit)` | 幼儿ID, 类型, 限制 | list[dict] | 获取记录 |
| `get_learning_stats(kid_id)` | 幼儿ID | dict | 学习统计 |

### 3.5 observations 表操作

| 方法 | 参数 | 返回 | 说明 |
|------|------|------|------|
| `add_observation(kid_id, observation_date, note_text, tags, photo_path)` | 幼儿ID, 日期, 内容, 标签, 照片 | int | 添加备注 |
| `get_observations(kid_id, tag)` | 幼儿ID, 标签 | list[dict] | 获取备注 |
| `update_observation(obs_id, data)` | 备注ID, 数据 | int | 更新备注 |
| `delete_observation(obs_id)` | 备注ID | int | 删除备注 |

### 3.6 config 表操作

| 方法 | 参数 | 返回 | 说明 |
|------|------|------|------|
| `set_config(key, value)` | 键, 值 | None | 设置配置（自动加密敏感值） |
| `get_config(key, default)` | 键, 默认值 | str | 获取配置（自动解密） |
| `get_all_config()` | 无 | dict | 获取所有配置 |

### 3.7 custom_content 表操作

| 方法 | 参数 | 返回 | 说明 |
|------|------|------|------|
| `add_custom_content(name, file_type, file_path, kid_id, category)` | 名称, 类型, 路径, 幼儿ID, 分类 | int | 添加内容 |
| `get_custom_contents(kid_id, category)` | 幼儿ID, 分类 | list[dict] | 获取内容 |
| `delete_custom_content(content_id)` | 内容ID | int | 删除内容 |

### 3.8 songs 表操作

| 方法 | 参数 | 返回 | 说明 |
|------|------|------|------|
| `add_song(title, title_en, lyrics, lyrics_en, audio_path, category, is_builtin)` | 各字段 | int | 添加儿歌 |
| `get_songs(category, is_builtin)` | 分类, 是否内置 | list[dict] | 获取儿歌列表 |
| `get_song(song_id)` | 儿歌ID | dict/None | 获取单首儿歌 |
| `update_song(song_id, data)` | ID, 数据 | int | 更新儿歌 |
| `delete_song(song_id)` | 儿歌ID | int | 删除儿歌 |

### 3.9 books 表操作

| 方法 | 参数 | 返回 | 说明 |
|------|------|------|------|
| `add_book(title, title_en, pages, category, is_builtin)` | 各字段 | int | 添加绘本 |
| `get_books(category, is_builtin)` | 分类, 是否内置 | list[dict] | 获取绘本列表 |
| `get_book(book_id)` | 绘本ID | dict/None | 获取单本绘本 |
| `update_book(book_id, data)` | ID, 数据 | int | 更新绘本 |
| `delete_book(book_id)` | 绘本ID | int | 删除绘本（级联删除页面） |

### 3.10 book_pages 表操作

| 方法 | 参数 | 返回 | 说明 |
|------|------|------|------|
| `add_book_page(book_id, page_num, image_path, text_cn, text_en, audio_path)` | 各字段 | int | 添加页面 |
| `get_book_pages(book_id)` | 绘本ID | list[dict] | 获取所有页面 |
| `get_book_page(page_id)` | 页面ID | dict/None | 获取单页 |
| `update_book_page(page_id, data)` | ID, 数据 | int | 更新页面 |
| `delete_book_page(page_id)` | 页面ID | int | 删除页面 |

### 3.11 words 表操作

| 方法 | 参数 | 返回 | 说明 |
|------|------|------|------|
| `add_word(word, word_en, image_path, audio_path, category, is_builtin)` | 各字段 | int | 添加单词 |
| `get_words(category, is_builtin)` | 分类, 是否内置 | list[dict] | 获取单词列表 |
| `get_word(word_id)` | 单词ID | dict/None | 获取单个单词 |
| `update_word(word_id, data)` | ID, 数据 | int | 更新单词 |
| `delete_word(word_id)` | 单词ID | int | 删除单词 |

### 3.12 统计方法

| 方法 | 参数 | 返回 | 说明 |
|------|------|------|------|
| `get_daily_stats(kid_id, date)` | 幼儿ID, 日期 | dict | 每日学习统计 |
| `get_recent_activity(kid_id, days)` | 幼儿ID, 天数 | list[dict] | 近期活动 |

---

## 4. 工具函数 API

文件: `utils/helpers.py`

### 4.1 密码哈希

```python
from utils.helpers import hash_password

hashed = hash_password("0000")
# 返回: SHA256 哈希字符串
```

### 4.2 时长格式化

```python
from utils.helpers import format_duration

formatted = format_duration(330)  # 5分30秒
# 返回: "05:30"
```

### 4.3 文件操作

```python
from utils.helpers import get_file_size, validate_file_type, check_file_size

# 获取文件大小（字节）
size = get_file_size("path/to/file.mp3")

# 验证文件类型
is_valid = validate_file_type("file.mp3", file_type="audio")

# 检查文件大小
is_ok = check_file_size("file.mp3", file_type="mp3")
```

### 4.4 安全处理

```python
from utils.helpers import safe_filename, generate_id

# 生成安全文件名
safe = safe_filename("../../../etc/passwd")
# 返回: "etcpasswd"

# 生成唯一ID
uid = generate_id()
# 返回: "20240608120000000000a1b2c3d4"
```

### 4.5 日期时间

```python
from utils.helpers import format_datetime, calculate_age

# 格式化日期时间
dt_str = format_datetime(fmt="%Y-%m-%d %H:%M:%S")

# 计算年龄
age = calculate_age(2020)
# 返回: 4 (假设当前年份为2024)
```

### 4.6 图片编码

```python
from utils.helpers import encode_image_base64

b64 = encode_image_base64("path/to/image.png")
# 返回: base64 编码字符串
```

---

## 5. 加密函数 API

文件: `utils/encryption.py`

### 5.1 核心加密/解密

```python
from utils.encryption import encrypt, decrypt

# 加密数据
encrypted = encrypt("敏感数据")
# 返回: "ENC:加密后的字符串"

# 解密数据
decrypted = decrypt("ENC:加密后的字符串")
# 返回: "敏感数据"
```

### 5.2 字典加密/解密

```python
from utils.encryption import encrypt_dict, decrypt_dict

# 加密字典中的指定字段
data = {"name": "小明", "age": 4}
encrypted = encrypt_dict(data, fields=["name"])

# 解密
decrypted = decrypt_dict(encrypted, fields=["name"])
```

### 5.3 业务便捷函数

```python
from utils.encryption import (
    encrypt_kid_data,      # 加密幼儿档案（加密name字段）
    decrypt_kid_data,      # 解密幼儿档案
    encrypt_observation_data,  # 加密观察记录（加密photo_path）
    decrypt_observation_data,  # 解密观察记录
    encrypt_config_value,  # 加密配置值（仅加密敏感配置）
    decrypt_config_value,  # 解密配置值
)
```

### 5.4 初始化检查

```python
from utils.encryption import init_encryption

init_encryption()  # 初始化加密模块，自动加载或生成密钥
```

---

## 6. 日志函数 API

文件: `utils/logger.py`

### 6.1 基础日志函数

```python
from utils.logger import log_debug, log_info, log_warning, log_error

log_debug("调试信息", module="test")
log_info("普通信息", module="app")
log_warning("警告信息", module="auth")
log_error("错误信息", module="db", exc_info=True)
```

### 6.2 装饰器

```python
from utils.logger import log_db_operation, log_file_upload, log_login_attempt

@log_db_operation("添加幼儿档案")
def add_kid(...):
    ...

@log_file_upload(module_name="upload")
def process_upload(file, ...):
    ...

@log_login_attempt(module_name="auth")
def authenticate(password, ...):
    ...
```

### 6.3 快捷日志函数

```python
from utils.logger import log_duration_lock, log_password_change

# 记录时长锁定
log_duration_lock(limit_minutes=15, used_seconds=900)

# 记录密码修改
log_password_change(success=True)
log_password_change(success=False, reason="旧密码错误")
```

### 6.4 日志查看

```python
from utils.logger import get_recent_logs, clear_logs

# 获取最近50行日志
logs = get_recent_logs(lines=50)

# 获取ERROR级别日志
error_logs = get_recent_logs(lines=50, level="ERROR")

# 清空日志
clear_logs()
```

---

## 7. 审计日志 API

文件: `utils/audit_logger.py`

### 7.1 审计事件类型

```python
from utils.audit_logger import AuditEventType

# 可用事件类型:
AuditEventType.LOGIN_SUCCESS          # 登录成功
AuditEventType.LOGIN_FAIL             # 登录失败
AuditEventType.PASSWORD_CHANGE        # 密码修改
AuditEventType.PASSWORD_RESET         # 密码重置
AuditEventType.DATA_EXPORT            # 数据导出
AuditEventType.DATA_DELETE            # 数据删除
AuditEventType.DURATION_LIMIT_CHANGE  # 时长限制修改
```

### 7.2 便捷记录函数

```python
from utils.audit_logger import (
    log_login_success, log_login_fail,
    log_password_change, log_password_reset,
    log_data_export, log_data_delete,
    log_duration_limit_change,
)

# 登录相关
log_login_success(user="家长")
log_login_fail(user="家长", reason="密码错误")

# 密码相关
log_password_change(user="家长")
log_password_reset(user="家长", method="幼儿信息验证")

# 数据操作
log_data_export(user="家长", export_type="学习记录")
log_data_delete(user="家长", delete_type="观察记录")

# 设置修改
log_duration_limit_change(user="家长", old_value=15, new_value=30)
```

### 7.3 通用记录函数

```python
from utils.audit_logger import log_audit_event, AuditEventType

log_audit_event(
    event_type=AuditEventType.LOGIN_SUCCESS,
    user="家长",
    details="家长专区登录成功",
    ip="192.168.1.1",
)
```

### 7.4 日志查询

```python
from utils.audit_logger import query_audit_logs, get_audit_log_summary, AuditEventType
from datetime import datetime, timedelta

# 按条件查询
logs = query_audit_logs(
    start_time=datetime.now() - timedelta(days=7),
    end_time=datetime.now(),
    event_type=AuditEventType.LOGIN_FAIL,
    user="家长",
    limit=100,
)
# 返回: [{"timestamp": "...", "event_type": "...", "user": "...", "details": "...", "ip": "..."}]

# 获取汇总统计
summary = get_audit_log_summary(days=7)
# 返回: {"total_events": 10, "event_counts": {...}, "login_fail_count": 2, "date_range": "..."}
```

### 7.5 日志管理

```python
from utils.audit_logger import clear_audit_logs

# 清空审计日志
clear_audit_logs()
```

---

## 8. 配置项说明

文件: `config.py`

### 8.1 版本信息

| 配置项 | 值 | 说明 |
|--------|-----|------|
| `VERSION` | "v1.5.4" | 当前版本号 |
| `APP_NAME` | "童言稚语播放器" | 应用名称 |
| `APP_DESCRIPTION` | "专为幼儿设计的多媒体学习播放器" | 应用描述 |

### 8.2 功能限制

| 配置项 | 值 | 说明 |
|--------|-----|------|
| `DEFAULT_DURATION_LIMIT` | 15 | 默认单次播放时长限制（分钟） |
| `MAX_KIDS_COUNT` | 4 | 支持的最大幼儿数量 |
| `FILE_SIZE_LIMIT["mp3"]` | 5 * 1024 * 1024 | 音频文件大小限制（5MB） |
| `FILE_SIZE_LIMIT["image"]` | 2 * 1024 * 1024 | 图片文件大小限制（2MB） |

### 8.3 路径配置

| 配置项 | 值 | 说明 |
|--------|-----|------|
| `BASE_DIR` | Path(__file__).parent | 项目根目录 |
| `DATABASE_PATH` | BASE_DIR / "assets" / "data" / "tongyan.db" | 数据库文件路径 |
| `ASSETS_DIR` | BASE_DIR / "assets" | 资源根目录 |
| `IMAGES_DIR` | ASSETS_DIR / "images" | 图片目录 |
| `AUDIO_DIR` | ASSETS_DIR / "audio" | 音频目录 |
| `DATA_DIR` | ASSETS_DIR / "data" | 数据目录 |
| `UPLOAD_DIR` | BASE_DIR / "uploads" | 上传文件目录 |

### 8.4 安全配置

| 配置项 | 值 | 说明 |
|--------|-----|------|
| `PASSWORD_SALT` | 环境变量或默认值 | 密码哈希盐值 |

> **安全提示**: 生产环境应通过环境变量 `TONGYAN_PASSWORD_SALT` 设置自定义盐值。

### 8.5 文件类型支持

| 配置项 | 值 | 说明 |
|--------|-----|------|
| `SUPPORTED_AUDIO_TYPES` | [".mp3", ".wav", ".ogg"] | 支持的音频格式 |
| `SUPPORTED_IMAGE_TYPES` | [".png", ".jpg", ".jpeg", ".gif", ".webp"] | 支持的图片格式 |

### 8.6 内容分类

```python
CONTENT_CATEGORIES = {
    "songs": ["经典儿歌", "英文儿歌", "睡前音乐", "律动歌曲"],
    "books": ["童话故事", "科普绘本", "国学经典", "英文绘本"],
    "words": ["动物", "水果", "颜色", "数字", "交通工具", "日常用品", "家庭"],
    "themes": ["启蒙认知", "语言发展", "数学思维", "艺术创造", "科学探索"],
}
```

### 8.7 界面配置

```python
PAGE_CONFIG = {
    "page_title": APP_NAME,      # 页面标题
    "page_icon": "🎵",           # 页面图标
    "layout": "wide",            # 布局模式
    "initial_sidebar_state": "expanded",  # 侧边栏初始状态
}
```

### 8.8 配色配置

| 配置项 | 值 | 说明 |
|--------|-----|------|
| `PRIMARY_COLOR` | "#FF6B6B" | 珊瑚红 - 主按钮、强调色 |
| `SECONDARY_COLOR` | "#4ECDC4" | 青绿色 - 次要元素 |
| `ACCENT_COLOR` | "#FF9F43" | 橙色 - 高亮 |
| `BACKGROUND_COLOR` | "#FFF8DC" | 玉米丝色 - 背景 |
| `CARD_BACKGROUND` | "rgba(255, 255, 255, 0.85)" | 卡片背景 |

---

## 9. 使用示例

### 9.1 添加幼儿并记录学习活动

```python
from database.db_manager import DBManager
from utils.helpers import calculate_age

db = DBManager()

# 添加幼儿
kid_id = db.add_kid(
    name="小明",
    nickname="明明",
    birth_year=2020,
)

# 记录学习活动
db.add_learning_log(
    kid_id=kid_id,
    content_type="songs",
    content_id=1,
    event_type="播放开始",
    duration=120,
)

# 获取学习统计
stats = db.get_learning_stats(kid_id)
print(f"总活动数: {stats['total_events']}")
```

### 9.2 家长验证和密码管理

```python
from database.db_manager import DBManager
from utils.helpers import hash_password
from utils.audit_logger import log_login_success, log_password_change

db = DBManager()

# 验证家长密码
stored_hash = db.get_config("parent_password_hash")
input_password = "0000"

if hash_password(input_password) == stored_hash:
    log_login_success()
    print("登录成功")
else:
    print("密码错误")

# 修改密码
new_hash = hash_password("new_password")
db.set_config("parent_password_hash", new_hash)
db.set_config("password_changed", "1")
log_password_change()
```

### 9.3 上传自定义内容

```python
from database.db_manager import DBManager
from pathlib import Path
from datetime import datetime

db = DBManager()

# 保存上传文件
save_dir = Path("assets/audio/uploads")
save_dir.mkdir(parents=True, exist_ok=True)
file_path = save_dir / f"song_{datetime.now().strftime('%Y%m%d%H%M%S')}.mp3"

# 写入文件内容
with open(file_path, "wb") as f:
    f.write(uploaded_file_bytes)

# 记录到数据库
content_id = db.add_custom_content(
    name="宝贝的第一首歌",
    file_type="audio",
    file_path=str(file_path),
    kid_id=1,
    category="自定义儿歌",
)
```

### 9.4 查询审计日志

```python
from utils.audit_logger import query_audit_logs, AuditEventType
from datetime import datetime, timedelta

# 查询最近7天的登录失败记录
logs = query_audit_logs(
    start_time=datetime.now() - timedelta(days=7),
    event_type=AuditEventType.LOGIN_FAIL,
    limit=50,
)

for log in logs:
    print(f"[{log['timestamp']}] {log['event_type']}: {log['details']} (IP: {log['ip']})")
```

### 9.5 加密敏感数据

```python
from utils.encryption import encrypt, decrypt, encrypt_dict, decrypt_dict

# 加密单个值
encrypted_name = encrypt("小明")
print(encrypted_name)  # ENC:...

decrypted_name = decrypt(encrypted_name)
print(decrypted_name)  # 小明

# 加密字典中的指定字段
kid_data = {"name": "小明", "birth_year": 2020}
encrypted = encrypt_dict(kid_data, fields=["name"])
decrypted = decrypt_dict(encrypted, fields=["name"])
```

---

## 10. 错误码说明

### 10.1 数据库错误

| 错误码 | 说明 | 处理方式 |
|--------|------|----------|
| `ValueError: 非法表名` | 表名不在白名单中 | 检查表名是否为: kids, learning_log, observations, config, custom_content, songs, books, book_pages, words |
| `sqlite3.IntegrityError` | 违反约束条件 | 检查外键约束、唯一约束 |
| `sqlite3.OperationalError` | 数据库操作错误 | 检查数据库文件是否被占用 |

### 10.2 文件操作错误

| 错误码 | 说明 | 处理方式 |
|--------|------|----------|
| `FileNotFoundError` | 文件不存在 | 检查文件路径是否正确 |
| `PermissionError` | 权限不足 | 检查文件/目录权限 |
| `OSError` | 系统级错误 | 检查磁盘空间和文件系统 |

### 10.3 加密错误

| 错误码 | 说明 | 处理方式 |
|--------|------|----------|
| `ImportError: cryptography库未安装` | 缺少加密库 | 运行 `pip install cryptography` |
| `InvalidToken` | 解密失败，密钥可能已更改 | 检查加密密钥是否正确 |

### 10.4 配置错误

| 错误码 | 说明 | 处理方式 |
|--------|------|----------|
| `KeyError` | 配置项不存在 | 检查配置键名是否正确 |
| `ValueError` | 配置值格式错误 | 检查配置值类型 |

### 10.5 审计日志错误

| 错误码 | 说明 | 处理方式 |
|--------|------|----------|
| `queue.Full` | 审计日志队列已满 | 系统会自动丢弃日志，检查日志写入性能 |
| `PermissionError` | 日志文件权限不足 | 检查 `assets/logs/` 目录权限 |

---

## 附录 A: 项目文件结构

```
tongyan_player/
├── app.py                  # 主入口文件
├── config.py               # 全局配置
├── requirements.txt        # 依赖列表
├── run.bat / run.sh        # 启动脚本
├── assets/                 # 资源文件
│   ├── audio/              # 音频资源
│   ├── images/             # 图片资源
│   ├── data/               # 数据库文件
│   └── logs/               # 日志文件
│       ├── tongyan.log     # 错误日志
│       └── audit.log       # 审计日志
├── database/               # 数据库模块
│   ├── db_manager.py       # 数据库管理器
│   ├── migrations.py       # 迁移管理
│   └── migrations/         # 迁移脚本
├── modules/                # 功能模块
│   ├── kids.py             # 幼儿档案
│   ├── songs.py            # 儿歌馆
│   ├── books.py            # 有声绘本
│   ├── words.py            # 单词卡
│   ├── themes.py           # 主题推荐
│   ├── records.py          # 学习记录
│   ├── notes.py            # 家长备注
│   ├── upload.py           # 自定义上传
│   ├── parent.py           # 家长专区
│   └── recommend.py        # 智能推荐
├── utils/                  # 工具模块
│   ├── helpers.py          # 通用工具函数
│   ├── encryption.py       # 加密模块
│   ├── logger.py           # 日志模块
│   └── audit_logger.py     # 审计日志模块
├── tests/                  # 测试模块
│   ├── test_db_manager.py
│   ├── test_helpers.py
│   └── test_config.py
└── docs/                   # 文档
    └── API.md              # API文档
```

## 附录 B: 版本历史

| 版本 | 日期 | 变更内容 |
|------|------|----------|
| v1.5.4 | 2024-06-08 | 添加加载状态提示、减少页面刷新、审计日志系统、API文档 |
| v1.5.3 | 2024 | 基础版本，包含核心功能模块 |

---

*文档结束 - 童言稚语播放器开发团队*
