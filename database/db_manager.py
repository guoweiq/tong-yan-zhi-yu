"""
数据库管理模块
提供SQLite数据库的初始化和CRUD操作
"""

import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional, Any, Tuple

from config import DATABASE_PATH
from utils.logger import log_info, log_error, log_warning
from utils.encryption import (
    encrypt_kid_data, decrypt_kid_data,
    encrypt_observation_data, decrypt_observation_data,
    encrypt_config_value, decrypt_config_value,
)

# 允许的表名白名单
ALLOWED_TABLES = {
    "kids", "learning_log", "observations", "config",
    "custom_content", "songs", "books", "book_pages", "words"
}


def _validate_table_name(table: str) -> None:
    """
    验证表名是否在白名单中
    
    参数:
        table: 表名
        
    抛出:
        ValueError: 如果表名不在白名单中
    """
    if table not in ALLOWED_TABLES:
        raise ValueError(f"非法表名: '{table}'。允许的表名: {', '.join(sorted(ALLOWED_TABLES))}")


class DBManager:
    """
    数据库管理器类（单例模式）
    负责数据库连接、表创建和CRUD操作
    """
    
    # 类变量存储单例实例
    _instance = None
    _initialized = False
    
    def __new__(cls, db_path: str = None):
        """
        单例模式实现
        确保只有一个数据库管理器实例
        """
        if cls._instance is None:
            cls._instance = super(DBManager, cls).__new__(cls)
        return cls._instance
    
    def __init__(self, db_path: str = None):
        """
        初始化数据库管理器
        
        参数:
            db_path: 数据库文件路径，默认使用配置中的路径
        """
        # 避免重复初始化
        if DBManager._initialized:
            return
        
        self.db_path = str(db_path) if db_path else str(DATABASE_PATH)
        # 确保数据库目录存在
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self._connection = None
        self.init_database()
        DBManager._initialized = True
    
    def _get_connection(self) -> sqlite3.Connection:
        """
        获取数据库连接
        
        返回:
            sqlite3连接对象
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # 使查询结果可以通过列名访问
        return conn
    
    def close(self):
        """
        关闭数据库连接
        清理单例实例，允许下次重新创建
        """
        if self._connection:
            try:
                self._connection.close()
            except Exception:
                pass
            self._connection = None
        DBManager._instance = None
        DBManager._initialized = False
    
    def init_database(self):
        """
        初始化数据库，创建所有必要的表
        并自动运行待执行的数据库迁移
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # 1. 幼儿档案表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS kids (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                nickname TEXT,
                birth_year INTEGER,
                avatar TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # 2. 学习记录表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS learning_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                kid_id INTEGER NOT NULL,
                content_type TEXT NOT NULL,
                content_id INTEGER NOT NULL,
                event_type TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                duration INTEGER DEFAULT 0,
                FOREIGN KEY (kid_id) REFERENCES kids(id) ON DELETE CASCADE
            )
        """)
        
        # 3. 家长观察记录表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS observations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                kid_id INTEGER NOT NULL,
                observation_date DATE NOT NULL,
                note_text TEXT,
                tags TEXT,
                photo_path TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (kid_id) REFERENCES kids(id) ON DELETE CASCADE
            )
        """)
        
        # 4. 系统配置表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS config (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        """)
        
        # 5. 自定义内容表（家长上传）
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS custom_content (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                kid_id INTEGER,
                name TEXT NOT NULL,
                file_type TEXT NOT NULL,
                file_path TEXT NOT NULL,
                category TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (kid_id) REFERENCES kids(id) ON DELETE SET NULL
            )
        """)
        
        # 6. 儿歌表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS songs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                title_en TEXT,
                lyrics TEXT,
                lyrics_en TEXT,
                audio_path TEXT,
                category TEXT,
                is_builtin INTEGER DEFAULT 1
            )
        """)
        
        # 7. 有声绘本表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                title_en TEXT,
                pages INTEGER DEFAULT 0,
                category TEXT,
                is_builtin INTEGER DEFAULT 1
            )
        """)
        
        # 8. 绘本页面表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS book_pages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                book_id INTEGER NOT NULL,
                page_num INTEGER NOT NULL,
                image_path TEXT,
                text_cn TEXT,
                text_en TEXT,
                audio_path TEXT,
                FOREIGN KEY (book_id) REFERENCES books(id) ON DELETE CASCADE
            )
        """)
        
        # 9. 单词卡表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS words (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                word TEXT NOT NULL,
                word_en TEXT,
                image_path TEXT,
                audio_path TEXT,
                category TEXT,
                is_builtin INTEGER DEFAULT 1
            )
        """)
        
        conn.commit()
        conn.close()
        
        # 初始化内置示例数据
        self._init_builtin_data()
        
        # 自动运行数据库迁移
        self._run_migrations()
    
    def _run_migrations(self):
        """
        自动运行待执行的数据库迁移
        在数据库初始化完成后调用
        """
        try:
            import importlib.util
            import os
            migrations_file = os.path.join(os.path.dirname(__file__), "migrations.py")
            spec = importlib.util.spec_from_file_location("migrations_module", migrations_file)
            migrations_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(migrations_module)
            migrations_module.migrate()
        except Exception as e:
            log_error(f"数据库迁移执行失败: {str(e)}", module="db_manager", exc_info=True)
    
    def _init_builtin_data(self):
        """
        初始化内置示例数据（儿歌、绘本、单词卡）
        仅在数据表为空时插入
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # 检查是否已有内置数据
        cursor.execute("SELECT COUNT(*) as count FROM songs WHERE is_builtin = 1")
        songs_count = cursor.fetchone()["count"]
        
        cursor.execute("SELECT COUNT(*) as count FROM books WHERE is_builtin = 1")
        books_count = cursor.fetchone()["count"]
        
        cursor.execute("SELECT COUNT(*) as count FROM words WHERE is_builtin = 1")
        words_count = cursor.fetchone()["count"]
        
        # ========== 插入儿歌示例数据（10首）==========
        if songs_count == 0:
            songs_data = [
                {
                    "title": "小星星",
                    "title_en": "Twinkle Twinkle Little Star",
                    "lyrics": """一闪一闪亮晶晶
满天都是小星星
挂在天上放光明
好像许多小眼睛
一闪一闪亮晶晶
满天都是小星星""",
                    "lyrics_en": """Twinkle, twinkle, little star
How I wonder what you are
Up above the world so high
Like a diamond in the sky
Twinkle, twinkle, little star
How I wonder what you are""",
                    "category": "经典儿歌",
                },
                {
                    "title": "两只老虎",
                    "title_en": "Two Tigers",
                    "lyrics": """两只老虎 两只老虎
跑得快 跑得快
一只没有耳朵
一只没有尾巴
真奇怪 真奇怪""",
                    "lyrics_en": """Two tigers, two tigers
Running fast, running fast
One has no ears
One has no tail
So strange, so strange""",
                    "category": "经典儿歌",
                },
                {
                    "title": "拔萝卜",
                    "title_en": "Pulling the Radish",
                    "lyrics": """拔萝卜 拔萝卜
嘿哟嘿哟拔萝卜
嘿哟嘿哟拔不动
老婆婆 快快来
快来帮我们拔萝卜""",
                    "lyrics_en": """Pull the radish, pull the radish
Heave-ho, heave-ho, pull the radish
Heave-ho, heave-ho, can't pull it out
Grandma, come quickly
Come help us pull the radish""",
                    "category": "经典儿歌",
                },
                {
                    "title": "小兔子乖乖",
                    "title_en": "Little Rabbit Be Good",
                    "lyrics": """小兔子乖乖 把门儿开开
快点儿开开 我要进来
不开不开我不开
妈妈没回来 谁来也不开""",
                    "lyrics_en": """Little rabbit, be good, open the door
Open it quickly, I want to come in
No, no, I won't open
Mommy's not back, I won't open for anyone""",
                    "category": "经典儿歌",
                },
                {
                    "title": "找朋友",
                    "title_en": "Looking for Friends",
                    "lyrics": """找呀找呀找朋友
找到一个好朋友
敬个礼呀握握手
你是我的好朋友
再见！""",
                    "lyrics_en": """Looking, looking for a friend
Found a good friend
Salute and shake hands
You are my good friend
Goodbye!""",
                    "category": "经典儿歌",
                },
                {
                    "title": "Baby Shark",
                    "title_en": "Baby Shark",
                    "lyrics": """Baby shark, doo doo doo doo doo doo
Baby shark, doo doo doo doo doo doo
Baby shark, doo doo doo doo doo doo
Baby shark!

Mommy shark, doo doo doo doo doo doo
Mommy shark, doo doo doo doo doo doo
Mommy shark!

Daddy shark, doo doo doo doo doo doo
Daddy shark!""",
                    "lyrics_en": """Baby shark, doo doo doo doo doo doo
Baby shark, doo doo doo doo doo doo
Baby shark, doo doo doo doo doo doo
Baby shark!

Mommy shark, doo doo doo doo doo doo
Mommy shark, doo doo doo doo doo doo
Mommy shark!

Daddy shark, doo doo doo doo doo doo
Daddy shark!""",
                    "category": "英文儿歌",
                },
                {
                    "title": "Wheels on the Bus",
                    "title_en": "Wheels on the Bus",
                    "lyrics": """The wheels on the bus go round and round
Round and round, round and round
The wheels on the bus go round and round
All through the town

The people on the bus go up and down
Up and down, up and down
The people on the bus go up and down
All through the town""",
                    "lyrics_en": """The wheels on the bus go round and round
Round and round, round and round
The wheels on the bus go round and round
All through the town

The people on the bus go up and down
Up and down, up and down
The people on the bus go up and down
All through the town""",
                    "category": "英文儿歌",
                },
                {
                    "title": "Five Little Monkeys",
                    "title_en": "Five Little Monkeys",
                    "lyrics": """Five little monkeys jumping on the bed
One fell off and bumped his head
Mama called the doctor and the doctor said
No more monkeys jumping on the bed!

Four little monkeys jumping on the bed...""",
                    "lyrics_en": """Five little monkeys jumping on the bed
One fell off and bumped his head
Mama called the doctor and the doctor said
No more monkeys jumping on the bed!

Four little monkeys jumping on the bed...""",
                    "category": "英文儿歌",
                },
                {
                    "title": "Twinkle Twinkle Little Star",
                    "title_en": "Twinkle Twinkle Little Star",
                    "lyrics": """Twinkle, twinkle, little star
How I wonder what you are
Up above the world so high
Like a diamond in the sky
Twinkle, twinkle, little star
How I wonder what you are""",
                    "lyrics_en": """Twinkle, twinkle, little star
How I wonder what you are
Up above the world so high
Like a diamond in the sky
Twinkle, twinkle, little star
How I wonder what you are""",
                    "category": "英文儿歌",
                },
                {
                    "title": "Old MacDonald Had a Farm",
                    "title_en": "Old MacDonald Had a Farm",
                    "lyrics": """Old MacDonald had a farm, E-I-E-I-O
And on his farm he had a cow, E-I-E-I-O
With a moo-moo here and a moo-moo there
Here a moo, there a moo, everywhere a moo-moo
Old MacDonald had a farm, E-I-E-I-O

Old MacDonald had a farm, E-I-E-I-O
And on his farm he had a pig, E-I-E-I-O
With an oink-oink here and an oink-oink there...""",
                    "lyrics_en": """Old MacDonald had a farm, E-I-E-I-O
And on his farm he had a cow, E-I-E-I-O
With a moo-moo here and a moo-moo there
Here a moo, there a moo, everywhere a moo-moo
Old MacDonald had a farm, E-I-E-I-O

Old MacDonald had a farm, E-I-E-I-O
And on his farm he had a pig, E-I-E-I-O
With an oink-oink here and an oink-oink there...""",
                    "category": "英文儿歌",
                },
            ]
            
            for song in songs_data:
                song["is_builtin"] = 1
                columns = ", ".join(song.keys())
                placeholders = ", ".join(["?"] * len(song))
                cursor.execute(
                    f"INSERT INTO songs ({columns}) VALUES ({placeholders})",
                    list(song.values())
                )
        
        # ========== 插入有声绘本示例数据（5本）==========
        if books_count == 0:
            books_data = [
                {
                    "title": "好饿的毛毛虫",
                    "title_en": "The Very Hungry Caterpillar",
                    "pages": 7,
                    "category": "童话故事",
                },
                {
                    "title": "棕色的熊",
                    "title_en": "Brown Bear, Brown Bear, What Do You See?",
                    "pages": 6,
                    "category": "英文绘本",
                },
                {
                    "title": "猜猜我有多爱你",
                    "title_en": "Guess How Much I Love You",
                    "pages": 8,
                    "category": "童话故事",
                },
                {
                    "title": "大卫不可以",
                    "title_en": "No, David!",
                    "pages": 5,
                    "category": "童话故事",
                },
                {
                    "title": "逃家小兔",
                    "title_en": "The Runaway Bunny",
                    "pages": 6,
                    "category": "童话故事",
                },
            ]
            
            for book in books_data:
                book["is_builtin"] = 1
                columns = ", ".join(book.keys())
                placeholders = ", ".join(["?"] * len(book))
                cursor.execute(
                    f"INSERT INTO books ({columns}) VALUES ({placeholders})",
                    list(book.values())
                )
            
            # 为每本绘本插入示例页面
            cursor.execute("SELECT id, title, pages FROM books")
            books_rows = cursor.fetchall()
            
            for book_row in books_rows:
                book_id = book_row["id"]
                book_title = book_row["title"]
                book_pages = book_row["pages"]
                
                for page_num in range(1, book_pages + 1):
                    cursor.execute(
                        """INSERT INTO book_pages 
                           (book_id, page_num, text_cn, text_en) 
                           VALUES (?, ?, ?, ?)""",
                        (
                            book_id,
                            page_num,
                            f"{book_title} - 第{page_num}页",
                            f"{book_title} - Page {page_num}",
                        )
                    )
        
        # ========== 插入单词卡示例数据（50个）==========
        if words_count == 0:
            words_data = [
                # 动物类（10个）
                {"word": "猫", "word_en": "Cat", "category": "动物"},
                {"word": "狗", "word_en": "Dog", "category": "动物"},
                {"word": "鸟", "word_en": "Bird", "category": "动物"},
                {"word": "鱼", "word_en": "Fish", "category": "动物"},
                {"word": "兔子", "word_en": "Rabbit", "category": "动物"},
                {"word": "大象", "word_en": "Elephant", "category": "动物"},
                {"word": "狮子", "word_en": "Lion", "category": "动物"},
                {"word": "熊猫", "word_en": "Panda", "category": "动物"},
                {"word": "猴子", "word_en": "Monkey", "category": "动物"},
                {"word": "熊", "word_en": "Bear", "category": "动物"},
                # 水果类（10个）
                {"word": "苹果", "word_en": "Apple", "category": "水果"},
                {"word": "香蕉", "word_en": "Banana", "category": "水果"},
                {"word": "橙子", "word_en": "Orange", "category": "水果"},
                {"word": "葡萄", "word_en": "Grape", "category": "水果"},
                {"word": "草莓", "word_en": "Strawberry", "category": "水果"},
                {"word": "西瓜", "word_en": "Watermelon", "category": "水果"},
                {"word": "梨", "word_en": "Pear", "category": "水果"},
                {"word": "桃子", "word_en": "Peach", "category": "水果"},
                {"word": "樱桃", "word_en": "Cherry", "category": "水果"},
                {"word": "柠檬", "word_en": "Lemon", "category": "水果"},
                # 颜色类（10个）
                {"word": "红色", "word_en": "Red", "category": "颜色"},
                {"word": "蓝色", "word_en": "Blue", "category": "颜色"},
                {"word": "黄色", "word_en": "Yellow", "category": "颜色"},
                {"word": "绿色", "word_en": "Green", "category": "颜色"},
                {"word": "紫色", "word_en": "Purple", "category": "颜色"},
                {"word": "橙色", "word_en": "Orange", "category": "颜色"},
                {"word": "粉色", "word_en": "Pink", "category": "颜色"},
                {"word": "黑色", "word_en": "Black", "category": "颜色"},
                {"word": "白色", "word_en": "White", "category": "颜色"},
                {"word": "棕色", "word_en": "Brown", "category": "颜色"},
                # 数字类（10个）
                {"word": "一", "word_en": "One", "category": "数字"},
                {"word": "二", "word_en": "Two", "category": "数字"},
                {"word": "三", "word_en": "Three", "category": "数字"},
                {"word": "四", "word_en": "Four", "category": "数字"},
                {"word": "五", "word_en": "Five", "category": "数字"},
                {"word": "六", "word_en": "Six", "category": "数字"},
                {"word": "七", "word_en": "Seven", "category": "数字"},
                {"word": "八", "word_en": "Eight", "category": "数字"},
                {"word": "九", "word_en": "Nine", "category": "数字"},
                {"word": "十", "word_en": "Ten", "category": "数字"},
                # 家庭类（10个）
                {"word": "爸爸", "word_en": "Dad", "category": "家庭"},
                {"word": "妈妈", "word_en": "Mom", "category": "家庭"},
                {"word": "爷爷", "word_en": "Grandpa", "category": "家庭"},
                {"word": "奶奶", "word_en": "Grandma", "category": "家庭"},
                {"word": "哥哥", "word_en": "Older Brother", "category": "家庭"},
                {"word": "姐姐", "word_en": "Older Sister", "category": "家庭"},
                {"word": "弟弟", "word_en": "Younger Brother", "category": "家庭"},
                {"word": "妹妹", "word_en": "Younger Sister", "category": "家庭"},
                {"word": "宝宝", "word_en": "Baby", "category": "家庭"},
                {"word": "家庭", "word_en": "Family", "category": "家庭"},
            ]
            
            for word in words_data:
                word["is_builtin"] = 1
                columns = ", ".join(word.keys())
                placeholders = ", ".join(["?"] * len(word))
                cursor.execute(
                    f"INSERT INTO words ({columns}) VALUES ({placeholders})",
                    list(word.values())
                )
        
        conn.commit()
        conn.close()
    
    # ==================== 通用CRUD方法 ====================
    
    def insert(self, table: str, data: Dict[str, Any]) -> int:
        """
        插入数据
        
        参数:
            table: 表名
            data: 要插入的数据字典
            
        返回:
            新插入记录的自增ID
            
        抛出:
            ValueError: 如果表名不在白名单中
        """
        # 表名白名单校验
        _validate_table_name(table)
        
        # 对敏感数据进行加密
        encrypted_data = self._encrypt_data_for_table(table, data)
        
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            columns = ", ".join(encrypted_data.keys())
            placeholders = ", ".join(["?"] * len(encrypted_data))
            values = list(encrypted_data.values())
            
            sql = f"INSERT INTO {table} ({columns}) VALUES ({placeholders})"
            cursor.execute(sql, values)
            
            last_id = cursor.lastrowid
            conn.commit()
            return last_id
        except Exception as e:
            log_error(f"数据库插入异常 [{table}]: {str(e)}", module="db_manager", exc_info=True)
            raise
        finally:
            conn.close()
    
    def update(self, table: str, data: Dict[str, Any], where: str, where_params: Tuple = ()) -> int:
        """
        更新数据
        
        参数:
            table: 表名
            data: 要更新的数据字典
            where: WHERE条件字符串
            where_params: WHERE条件参数
            
        返回:
            受影响的行数
            
        抛出:
            ValueError: 如果表名不在白名单中
        """
        # 表名白名单校验
        _validate_table_name(table)
        
        # 对敏感数据进行加密
        encrypted_data = self._encrypt_data_for_table(table, data)
        
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            set_clause = ", ".join([f"{k} = ?" for k in encrypted_data.keys()])
            values = list(encrypted_data.values()) + list(where_params)
            
            sql = f"UPDATE {table} SET {set_clause} WHERE {where}"
            cursor.execute(sql, values)
            
            affected = cursor.rowcount
            conn.commit()
            return affected
        except Exception as e:
            log_error(f"数据库更新异常 [{table}]: {str(e)}", module="db_manager", exc_info=True)
            raise
        finally:
            conn.close()
    
    def delete(self, table: str, where: str, where_params: Tuple = ()) -> int:
        """
        删除数据
        
        参数:
            table: 表名
            where: WHERE条件字符串
            where_params: WHERE条件参数
            
        返回:
            受影响的行数
            
        抛出:
            ValueError: 如果表名不在白名单中
        """
        # 表名白名单校验
        _validate_table_name(table)
        
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            sql = f"DELETE FROM {table} WHERE {where}"
            cursor.execute(sql, where_params)
            
            affected = cursor.rowcount
            conn.commit()
            return affected
        except Exception as e:
            log_error(f"数据库删除异常 [{table}]: {str(e)}", module="db_manager", exc_info=True)
            raise
        finally:
            conn.close()
    
    def query(self, sql: str, params: Tuple = ()) -> List[Dict[str, Any]]:
        """
        执行查询
        
        参数:
            sql: SQL查询语句
            params: 查询参数
            
        返回:
            查询结果列表，每项为字典
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(sql, params)
            rows = cursor.fetchall()
            
            result = [dict(row) for row in rows]
            # 对查询结果中的敏感字段进行解密
            result = self._decrypt_rows_for_query(sql, result)
            return result
        except Exception as e:
            log_error(f"数据库查询异常: {str(e)}", module="db_manager", exc_info=True)
            raise
        finally:
            conn.close()
    
    def query_one(self, sql: str, params: Tuple = ()) -> Optional[Dict[str, Any]]:
        """
        执行查询，返回单条记录
        
        参数:
            sql: SQL查询语句
            params: 查询参数
            
        返回:
            单条记录字典，无结果返回None
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute(sql, params)
            row = cursor.fetchone()
            
            result = dict(row) if row else None
            # 对查询结果中的敏感字段进行解密
            if result:
                result = self._decrypt_rows_for_query(sql, [result])[0]
            return result
        except Exception as e:
            log_error(f"数据库查询异常: {str(e)}", module="db_manager", exc_info=True)
            raise
        finally:
            conn.close()
    
    # ==================== 加密/解密辅助方法 ====================
    
    def _encrypt_data_for_table(self, table: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        根据表名对敏感数据进行加密
        
        参数:
            table: 表名
            data: 原始数据字典
            
        返回:
            加密后的数据字典
        """
        if table == "kids":
            return encrypt_kid_data(data)
        elif table == "observations":
            return encrypt_observation_data(data)
        elif table == "config":
            result = data.copy()
            for key, value in result.items():
                if isinstance(value, str):
                    result[key] = encrypt_config_value(key, value)
            return result
        return data
    
    def _decrypt_rows_for_query(self, sql: str, rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        根据SQL语句判断表名，对查询结果中的敏感字段进行解密
        
        参数:
            sql: SQL查询语句
            rows: 查询结果列表
            
        返回:
            解密后的结果列表
        """
        sql_lower = sql.lower()
        
        if "from kids" in sql_lower or "into kids" in sql_lower:
            return [decrypt_kid_data(row) for row in rows]
        elif "from observations" in sql_lower or "into observations" in sql_lower:
            return [decrypt_observation_data(row) for row in rows]
        elif "from config" in sql_lower or "into config" in sql_lower:
            result = []
            for row in rows:
                decrypted_row = dict(row)
                if "key" in decrypted_row and "value" in decrypted_row:
                    decrypted_row["value"] = decrypt_config_value(
                        decrypted_row["key"], decrypted_row["value"]
                    )
                result.append(decrypted_row)
            return result
        return rows
    
    # ==================== kids 表操作 ====================
    
    def add_kid(self, name: str, nickname: str = None, birth_year: int = None, avatar: str = None) -> int:
        """
        添加幼儿档案
        
        参数:
            name: 幼儿姓名
            nickname: 昵称
            birth_year: 出生年份
            avatar: 头像路径
            
        返回:
            新幼儿ID
        """
        data = {
            "name": name,
            "nickname": nickname,
            "birth_year": birth_year,
            "avatar": avatar,
        }
        return self.insert("kids", data)
    
    def get_kid(self, kid_id: int) -> Optional[Dict[str, Any]]:
        """
        获取单个幼儿信息
        
        参数:
            kid_id: 幼儿ID
            
        返回:
            幼儿信息字典
        """
        return self.query_one("SELECT * FROM kids WHERE id = ?", (kid_id,))
    
    def get_all_kids(self) -> List[Dict[str, Any]]:
        """
        获取所有幼儿档案
        
        返回:
            幼儿信息列表
        """
        return self.query("SELECT * FROM kids ORDER BY created_at")
    
    def update_kid(self, kid_id: int, data: Dict[str, Any]) -> int:
        """
        更新幼儿信息
        
        参数:
            kid_id: 幼儿ID
            data: 要更新的字段
            
        返回:
            受影响的行数
        """
        return self.update("kids", data, "id = ?", (kid_id,))
    
    def delete_kid(self, kid_id: int) -> int:
        """
        删除幼儿档案
        
        参数:
            kid_id: 幼儿ID
            
        返回:
            受影响的行数
        """
        return self.delete("kids", "id = ?", (kid_id,))
    
    # ==================== learning_log 表操作 ====================
    
    def add_learning_log(self, kid_id: int, content_type: str, content_id: int, 
                         event_type: str, duration: int = 0) -> int:
        """
        添加学习记录
        
        参数:
            kid_id: 幼儿ID
            content_type: 内容类型
            content_id: 内容ID
            event_type: 事件类型
            duration: 时长（秒）
            
        返回:
            新记录ID
        """
        data = {
            "kid_id": kid_id,
            "content_type": content_type,
            "content_id": content_id,
            "event_type": event_type,
            "duration": duration,
        }
        return self.insert("learning_log", data)
    
    def get_learning_logs(self, kid_id: int = None, content_type: str = None,
                          limit: int = 100) -> List[Dict[str, Any]]:
        """
        获取学习记录
        
        参数:
            kid_id: 幼儿ID，None表示全部
            content_type: 内容类型过滤
            limit: 返回数量限制
            
        返回:
            学习记录列表
        """
        sql = "SELECT * FROM learning_log WHERE 1=1"
        params = []
        
        if kid_id is not None:
            sql += " AND kid_id = ?"
            params.append(kid_id)
        if content_type:
            sql += " AND content_type = ?"
            params.append(content_type)
        
        sql += " ORDER BY timestamp DESC LIMIT ?"
        params.append(limit)
        
        return self.query(sql, tuple(params))
    
    def get_learning_stats(self, kid_id: int) -> Dict[str, Any]:
        """
        获取学习统计
        
        参数:
            kid_id: 幼儿ID
            
        返回:
            统计信息字典
        """
        sql = """
            SELECT 
                content_type,
                COUNT(*) as count,
                SUM(duration) as total_duration
            FROM learning_log
            WHERE kid_id = ?
            GROUP BY content_type
        """
        return {
            "details": self.query(sql, (kid_id,)),
            "total_events": self.query_one(
                "SELECT COUNT(*) as count FROM learning_log WHERE kid_id = ?", (kid_id,)
            ),
        }
    
    # ==================== observations 表操作 ====================
    
    def add_observation(self, kid_id: int, observation_date: str, note_text: str,
                        tags: str = None, photo_path: str = None) -> int:
        """
        添加家长观察记录
        
        参数:
            kid_id: 幼儿ID
            observation_date: 观察日期（YYYY-MM-DD）
            note_text: 备注内容
            tags: 标签，多个用逗号分隔
            photo_path: 照片路径
            
        返回:
            新记录ID
        """
        data = {
            "kid_id": kid_id,
            "observation_date": observation_date,
            "note_text": note_text,
            "tags": tags,
            "photo_path": photo_path,
        }
        return self.insert("observations", data)
    
    def get_observations(self, kid_id: int = None, tag: str = None) -> List[Dict[str, Any]]:
        """
        获取观察记录
        
        参数:
            kid_id: 幼儿ID
            tag: 标签过滤
            
        返回:
            观察记录列表
        """
        sql = "SELECT * FROM observations WHERE 1=1"
        params = []
        
        if kid_id is not None:
            sql += " AND kid_id = ?"
            params.append(kid_id)
        if tag:
            sql += " AND tags LIKE ?"
            params.append(f"%{tag}%")
        
        sql += " ORDER BY observation_date DESC"
        return self.query(sql, tuple(params))
    
    def update_observation(self, obs_id: int, data: Dict[str, Any]) -> int:
        """
        更新观察记录
        
        参数:
            obs_id: 记录ID
            data: 要更新的字段
            
        返回:
            受影响的行数
        """
        return self.update("observations", data, "id = ?", (obs_id,))
    
    def delete_observation(self, obs_id: int) -> int:
        """
        删除观察记录
        
        参数:
            obs_id: 记录ID
            
        返回:
            受影响的行数
        """
        return self.delete("observations", "id = ?", (obs_id,))
    
    # ==================== config 表操作 ====================
    
    def set_config(self, key: str, value: str):
        """
        设置配置项
        敏感配置值会自动加密
        
        参数:
            key: 配置键
            value: 配置值
        """
        # 对敏感配置进行加密
        encrypted_value = encrypt_config_value(key, value)
        
        conn = self._get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT OR REPLACE INTO config (key, value) VALUES (?, ?)",
                (key, encrypted_value)
            )
            conn.commit()
        except Exception as e:
            log_error(f"设置配置项异常 [{key}]: {str(e)}", module="db_manager", exc_info=True)
            raise
        finally:
            conn.close()
    
    def get_config(self, key: str, default: str = None) -> str:
        """
        获取配置项
        敏感配置值会自动解密
        
        参数:
            key: 配置键
            default: 默认值
            
        返回:
            配置值
        """
        try:
            result = self.query_one("SELECT value FROM config WHERE key = ?", (key,))
            if result and "value" in result:
                # 解密敏感配置值
                return decrypt_config_value(key, result["value"])
            return default
        except Exception as e:
            log_error(f"获取配置项异常 [{key}]: {str(e)}", module="db_manager", exc_info=True)
            return default
    
    def get_all_config(self) -> Dict[str, str]:
        """
        获取所有配置
        
        返回:
            配置字典
        """
        rows = self.query("SELECT key, value FROM config")
        return {row["key"]: row["value"] for row in rows}
    
    # ==================== custom_content 表操作 ====================
    
    def add_custom_content(self, name: str, file_type: str, file_path: str,
                           kid_id: int = None, category: str = None) -> int:
        """
        添加自定义内容
        
        参数:
            name: 内容名称
            file_type: 文件类型
            file_path: 文件路径
            kid_id: 关联幼儿ID
            category: 分类
            
        返回:
            新内容ID
        """
        data = {
            "kid_id": kid_id,
            "name": name,
            "file_type": file_type,
            "file_path": file_path,
            "category": category,
        }
        return self.insert("custom_content", data)
    
    def get_custom_contents(self, kid_id: int = None, category: str = None) -> List[Dict[str, Any]]:
        """
        获取自定义内容
        
        参数:
            kid_id: 幼儿ID
            category: 分类过滤
            
        返回:
            自定义内容列表
        """
        sql = "SELECT * FROM custom_content WHERE 1=1"
        params = []
        
        if kid_id is not None:
            sql += " AND kid_id = ?"
            params.append(kid_id)
        if category:
            sql += " AND category = ?"
            params.append(category)
        
        sql += " ORDER BY created_at DESC"
        return self.query(sql, tuple(params))
    
    def delete_custom_content(self, content_id: int) -> int:
        """
        删除自定义内容
        
        参数:
            content_id: 内容ID
            
        返回:
            受影响的行数
        """
        return self.delete("custom_content", "id = ?", (content_id,))
    
    # ==================== songs 表操作 ====================
    
    def add_song(self, title: str, title_en: str = None, lyrics: str = None,
                 lyrics_en: str = None, audio_path: str = None, category: str = None,
                 is_builtin: int = 1) -> int:
        """
        添加儿歌
        
        参数:
            title: 中文标题
            title_en: 英文标题
            lyrics: 中文歌词
            lyrics_en: 英文歌词
            audio_path: 音频路径
            category: 分类
            is_builtin: 是否内置
            
        返回:
            新儿歌ID
        """
        data = {
            "title": title,
            "title_en": title_en,
            "lyrics": lyrics,
            "lyrics_en": lyrics_en,
            "audio_path": audio_path,
            "category": category,
            "is_builtin": is_builtin,
        }
        return self.insert("songs", data)
    
    def get_songs(self, category: str = None, is_builtin: int = None) -> List[Dict[str, Any]]:
        """
        获取儿歌列表
        
        参数:
            category: 分类过滤
            is_builtin: 是否内置过滤
            
        返回:
            儿歌列表
        """
        sql = "SELECT * FROM songs WHERE 1=1"
        params = []
        
        if category:
            sql += " AND category = ?"
            params.append(category)
        if is_builtin is not None:
            sql += " AND is_builtin = ?"
            params.append(is_builtin)
        
        sql += " ORDER BY id"
        return self.query(sql, tuple(params))
    
    def get_song(self, song_id: int) -> Optional[Dict[str, Any]]:
        """
        获取单首儿歌
        
        参数:
            song_id: 儿歌ID
            
        返回:
            儿歌信息
        """
        return self.query_one("SELECT * FROM songs WHERE id = ?", (song_id,))
    
    def update_song(self, song_id: int, data: Dict[str, Any]) -> int:
        """
        更新儿歌信息
        
        参数:
            song_id: 儿歌ID
            data: 要更新的字段
            
        返回:
            受影响的行数
        """
        return self.update("songs", data, "id = ?", (song_id,))
    
    def delete_song(self, song_id: int) -> int:
        """
        删除儿歌
        
        参数:
            song_id: 儿歌ID
            
        返回:
            受影响的行数
        """
        return self.delete("songs", "id = ?", (song_id,))
    
    # ==================== books 表操作 ====================
    
    def add_book(self, title: str, title_en: str = None, pages: int = 0,
                 category: str = None, is_builtin: int = 1) -> int:
        """
        添加有声绘本
        
        参数:
            title: 中文标题
            title_en: 英文标题
            pages: 页数
            category: 分类
            is_builtin: 是否内置
            
        返回:
            新绘本ID
        """
        data = {
            "title": title,
            "title_en": title_en,
            "pages": pages,
            "category": category,
            "is_builtin": is_builtin,
        }
        return self.insert("books", data)
    
    def get_books(self, category: str = None, is_builtin: int = None) -> List[Dict[str, Any]]:
        """
        获取绘本列表
        
        参数:
            category: 分类过滤
            is_builtin: 是否内置过滤
            
        返回:
            绘本列表
        """
        sql = "SELECT * FROM books WHERE 1=1"
        params = []
        
        if category:
            sql += " AND category = ?"
            params.append(category)
        if is_builtin is not None:
            sql += " AND is_builtin = ?"
            params.append(is_builtin)
        
        sql += " ORDER BY id"
        return self.query(sql, tuple(params))
    
    def get_book(self, book_id: int) -> Optional[Dict[str, Any]]:
        """
        获取单本绘本
        
        参数:
            book_id: 绘本ID
            
        返回:
            绘本信息
        """
        return self.query_one("SELECT * FROM books WHERE id = ?", (book_id,))
    
    def update_book(self, book_id: int, data: Dict[str, Any]) -> int:
        """
        更新绘本信息
        
        参数:
            book_id: 绘本ID
            data: 要更新的字段
            
        返回:
            受影响的行数
        """
        return self.update("books", data, "id = ?", (book_id,))
    
    def delete_book(self, book_id: int) -> int:
        """
        删除绘本（级联删除页面）
        
        参数:
            book_id: 绘本ID
            
        返回:
            受影响的行数
        """
        return self.delete("books", "id = ?", (book_id,))
    
    # ==================== book_pages 表操作 ====================
    
    def add_book_page(self, book_id: int, page_num: int, image_path: str = None,
                      text_cn: str = None, text_en: str = None, audio_path: str = None) -> int:
        """
        添加绘本页面
        
        参数:
            book_id: 绘本ID
            page_num: 页码
            image_path: 图片路径
            text_cn: 中文文本
            text_en: 英文文本
            audio_path: 音频路径
            
        返回:
            新页面ID
        """
        data = {
            "book_id": book_id,
            "page_num": page_num,
            "image_path": image_path,
            "text_cn": text_cn,
            "text_en": text_en,
            "audio_path": audio_path,
        }
        return self.insert("book_pages", data)
    
    def get_book_pages(self, book_id: int) -> List[Dict[str, Any]]:
        """
        获取绘本的所有页面
        
        参数:
            book_id: 绘本ID
            
        返回:
            页面列表
        """
        return self.query(
            "SELECT * FROM book_pages WHERE book_id = ? ORDER BY page_num",
            (book_id,)
        )
    
    def get_book_page(self, page_id: int) -> Optional[Dict[str, Any]]:
        """
        获取单页
        
        参数:
            page_id: 页面ID
            
        返回:
            页面信息
        """
        return self.query_one("SELECT * FROM book_pages WHERE id = ?", (page_id,))
    
    def update_book_page(self, page_id: int, data: Dict[str, Any]) -> int:
        """
        更新页面信息
        
        参数:
            page_id: 页面ID
            data: 要更新的字段
            
        返回:
            受影响的行数
        """
        return self.update("book_pages", data, "id = ?", (page_id,))
    
    def delete_book_page(self, page_id: int) -> int:
        """
        删除页面
        
        参数:
            page_id: 页面ID
            
        返回:
            受影响的行数
        """
        return self.delete("book_pages", "id = ?", (page_id,))
    
    # ==================== words 表操作 ====================
    
    def add_word(self, word: str, word_en: str = None, image_path: str = None,
                 audio_path: str = None, category: str = None, is_builtin: int = 1) -> int:
        """
        添加单词卡
        
        参数:
            word: 中文单词
            word_en: 英文单词
            image_path: 图片路径
            audio_path: 音频路径
            category: 分类
            is_builtin: 是否内置
            
        返回:
            新单词ID
        """
        data = {
            "word": word,
            "word_en": word_en,
            "image_path": image_path,
            "audio_path": audio_path,
            "category": category,
            "is_builtin": is_builtin,
        }
        return self.insert("words", data)
    
    def get_words(self, category: str = None, is_builtin: int = None) -> List[Dict[str, Any]]:
        """
        获取单词卡列表
        
        参数:
            category: 分类过滤
            is_builtin: 是否内置过滤
            
        返回:
            单词卡列表
        """
        sql = "SELECT * FROM words WHERE 1=1"
        params = []
        
        if category:
            sql += " AND category = ?"
            params.append(category)
        if is_builtin is not None:
            sql += " AND is_builtin = ?"
            params.append(is_builtin)
        
        sql += " ORDER BY id"
        return self.query(sql, tuple(params))
    
    def get_word(self, word_id: int) -> Optional[Dict[str, Any]]:
        """
        获取单个单词卡
        
        参数:
            word_id: 单词ID
            
        返回:
            单词信息
        """
        return self.query_one("SELECT * FROM words WHERE id = ?", (word_id,))
    
    def update_word(self, word_id: int, data: Dict[str, Any]) -> int:
        """
        更新单词卡信息
        
        参数:
            word_id: 单词ID
            data: 要更新的字段
            
        返回:
            受影响的行数
        """
        return self.update("words", data, "id = ?", (word_id,))
    
    def delete_word(self, word_id: int) -> int:
        """
        删除单词卡
        
        参数:
            word_id: 单词ID
            
        返回:
            受影响的行数
        """
        return self.delete("words", "id = ?", (word_id,))
    
    # ==================== 统计与报表 ====================
    
    def get_daily_stats(self, kid_id: int, date: str = None) -> Dict[str, Any]:
        """
        获取每日学习统计
        
        参数:
            kid_id: 幼儿ID
            date: 日期（YYYY-MM-DD），默认今天
            
        返回:
            统计信息
        """
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        
        sql = """
            SELECT 
                content_type,
                COUNT(*) as event_count,
                SUM(duration) as total_duration
            FROM learning_log
            WHERE kid_id = ? AND DATE(timestamp) = ?
            GROUP BY content_type
        """
        return {
            "date": date,
            "details": self.query(sql, (kid_id, date)),
        }
    
    def get_recent_activity(self, kid_id: int, days: int = 7) -> List[Dict[str, Any]]:
        """
        获取近期活动
        
        参数:
            kid_id: 幼儿ID
            days: 最近天数
            
        返回:
            活动列表
        """
        sql = """
            SELECT * FROM learning_log
            WHERE kid_id = ? AND timestamp >= datetime('now', '-{} days')
            ORDER BY timestamp DESC
        """.format(days)
        return self.query(sql, (kid_id,))
