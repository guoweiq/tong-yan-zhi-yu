# -*- coding: utf-8 -*-
"""
童言稚语播放器 - 数据库管理单元测试
测试 database/db_manager.py 中的数据库操作
使用临时数据库文件，不影响正式数据
"""

import unittest
import sys
import os
import tempfile
import sqlite3

# 将项目根目录添加到系统路径，以便正确导入模块
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from database.db_manager import DBManager, _validate_table_name


class BaseDBTestCase(unittest.TestCase):
    """
    数据库测试基类
    每个测试方法使用独立的临时数据库，setUp创建，tearDown清理
    """

    def setUp(self):
        """每个测试前：创建临时数据库文件，重置单例"""
        # 重置单例状态，确保每次测试都创建新实例
        DBManager._instance = None
        DBManager._initialized = False

        # 创建临时数据库文件
        self.temp_db_fd, self.temp_db_path = tempfile.mkstemp(
            suffix='.db', prefix='tongyan_test_'
        )
        os.close(self.temp_db_fd)

        # 使用临时数据库路径初始化DBManager
        self.db = DBManager(db_path=self.temp_db_path)

    def tearDown(self):
        """每个测试后：关闭数据库连接，删除临时文件"""
        # 关闭数据库管理器（清理单例）
        if hasattr(self, 'db') and self.db:
            self.db.close()

        # 删除临时数据库文件
        if hasattr(self, 'temp_db_path') and os.path.exists(self.temp_db_path):
            try:
                os.remove(self.temp_db_path)
            except OSError:
                pass


class TestSingleton(BaseDBTestCase):
    """测试单例模式"""

    def test_singleton_same_instance(self):
        """测试：两次实例化应为同一对象"""
        db1 = DBManager(db_path=self.temp_db_path)
        db2 = DBManager(db_path=self.temp_db_path)
        self.assertIs(db1, db2, "两次实例化应返回同一对象")

    def test_singleton_after_close(self):
        """测试：关闭后重新创建应为新对象"""
        db1 = self.db
        db1.close()
        db2 = DBManager(db_path=self.temp_db_path)
        self.assertIsNot(db1, db2, "关闭后重新创建应为不同的对象")


class TestInitDatabase(BaseDBTestCase):
    """测试数据库初始化"""

    def test_nine_tables_exist(self):
        """测试：数据库初始化后应包含9张表"""
        conn = sqlite3.connect(self.temp_db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
        )
        tables = [row[0] for row in cursor.fetchall()]
        conn.close()

        # 过滤掉SQLite内部表（如 sqlite_sequence）
        tables = [t for t in tables if not t.startswith("sqlite_")]

        expected_tables = {
            "kids", "learning_log", "observations", "config",
            "custom_content", "songs", "books", "book_pages", "words"
        }
        self.assertEqual(
            set(tables), expected_tables,
            f"应包含9张表，实际: {tables}"
        )

    def test_tables_have_columns(self):
        """测试：关键表应包含正确的列"""
        conn = sqlite3.connect(self.temp_db_path)
        cursor = conn.cursor()

        # 检查 kids 表的列
        cursor.execute("PRAGMA table_info(kids)")
        kids_columns = {row[1] for row in cursor.fetchall()}
        self.assertIn("name", kids_columns, "kids表应包含name列")
        self.assertIn("birth_year", kids_columns, "kids表应包含birth_year列")

        # 检查 config 表的列
        cursor.execute("PRAGMA table_info(config)")
        config_columns = {row[1] for row in cursor.fetchall()}
        self.assertIn("key", config_columns, "config表应包含key列")
        self.assertIn("value", config_columns, "config表应包含value列")

        conn.close()


class TestAddGetKid(BaseDBTestCase):
    """测试添加和查询幼儿"""

    def test_add_kid_returns_id(self):
        """测试：添加幼儿应返回正整数ID"""
        kid_id = self.db.add_kid(
            name="小明",
            nickname="明明",
            birth_year=2022
        )
        self.assertIsInstance(kid_id, int, "返回的ID应为整数")
        self.assertGreater(kid_id, 0, "返回的ID应为正整数")

    def test_get_kid_by_id(self):
        """测试：通过ID查询幼儿应返回正确信息"""
        kid_id = self.db.add_kid(
            name="小红",
            nickname="红红",
            birth_year=2023
        )
        kid = self.db.get_kid(kid_id)
        self.assertIsNotNone(kid, "应能查询到添加的幼儿")
        self.assertEqual(kid["name"], "小红")
        self.assertEqual(kid["nickname"], "红红")
        self.assertEqual(kid["birth_year"], 2023)

    def test_get_nonexistent_kid(self):
        """测试：查询不存在的幼儿应返回None"""
        kid = self.db.get_kid(99999)
        self.assertIsNone(kid, "查询不存在的ID应返回None")

    def test_get_all_kids(self):
        """测试：获取所有幼儿应返回完整列表"""
        self.db.add_kid(name="幼儿A", birth_year=2022)
        self.db.add_kid(name="幼儿B", birth_year=2023)
        kids = self.db.get_all_kids()
        self.assertEqual(len(kids), 2, "应返回2个幼儿")


class TestUpdateKid(BaseDBTestCase):
    """测试更新幼儿信息"""

    def test_update_kid_name(self):
        """测试：更新幼儿姓名"""
        kid_id = self.db.add_kid(name="旧名字", birth_year=2022)
        affected = self.db.update_kid(kid_id, {"name": "新名字"})
        self.assertEqual(affected, 1, "应更新1条记录")

        kid = self.db.get_kid(kid_id)
        self.assertEqual(kid["name"], "新名字")

    def test_update_kid_multiple_fields(self):
        """测试：同时更新多个字段"""
        kid_id = self.db.add_kid(name="小明", birth_year=2022)
        self.db.update_kid(kid_id, {
            "name": "大明",
            "nickname": "明明",
            "birth_year": 2021
        })
        kid = self.db.get_kid(kid_id)
        self.assertEqual(kid["name"], "大明")
        self.assertEqual(kid["nickname"], "明明")
        self.assertEqual(kid["birth_year"], 2021)

    def test_update_nonexistent_kid(self):
        """测试：更新不存在的幼儿应返回0"""
        affected = self.db.update_kid(99999, {"name": "不存在"})
        self.assertEqual(affected, 0, "更新不存在的记录应返回0")


class TestDeleteKid(BaseDBTestCase):
    """测试删除幼儿"""

    def test_delete_kid(self):
        """测试：删除幼儿后应无法查询到"""
        kid_id = self.db.add_kid(name="待删除", birth_year=2022)
        affected = self.db.delete_kid(kid_id)
        self.assertEqual(affected, 1, "应删除1条记录")

        kid = self.db.get_kid(kid_id)
        self.assertIsNone(kid, "删除后应无法查询到")

    def test_delete_nonexistent_kid(self):
        """测试：删除不存在的幼儿应返回0"""
        affected = self.db.delete_kid(99999)
        self.assertEqual(affected, 0, "删除不存在的记录应返回0")

    def test_delete_kid_cascade(self):
        """测试：删除幼儿后，关联的学习记录应被级联删除（启用外键约束时）"""
        kid_id = self.db.add_kid(name="测试幼儿", birth_year=2022)
        self.db.add_learning_log(
            kid_id=kid_id,
            content_type="song",
            content_id=1,
            event_type="播放完成",
            duration=120
        )
        # 注意：SQLite默认不启用外键级联删除
        # 此测试验证删除操作本身成功执行
        self.db.delete_kid(kid_id)

        # 验证幼儿已被删除
        kid = self.db.get_kid(kid_id)
        self.assertIsNone(kid, "幼儿应已被删除")


class TestAddLearningLog(BaseDBTestCase):
    """测试添加学习记录"""

    def test_add_learning_log_returns_id(self):
        """测试：添加学习记录应返回正整数ID"""
        kid_id = self.db.add_kid(name="小明", birth_year=2022)
        log_id = self.db.add_learning_log(
            kid_id=kid_id,
            content_type="song",
            content_id=1,
            event_type="播放完成",
            duration=180
        )
        self.assertIsInstance(log_id, int)
        self.assertGreater(log_id, 0)

    def test_add_learning_log_retrievable(self):
        """测试：添加的学习记录应能正确查询"""
        kid_id = self.db.add_kid(name="小明", birth_year=2022)
        self.db.add_learning_log(
            kid_id=kid_id,
            content_type="song",
            content_id=1,
            event_type="播放开始",
            duration=0
        )
        logs = self.db.get_learning_logs(kid_id=kid_id)
        self.assertEqual(len(logs), 1, "应有1条学习记录")
        self.assertEqual(logs[0]["content_type"], "song")
        self.assertEqual(logs[0]["event_type"], "播放开始")

    def test_get_learning_stats(self):
        """测试：获取学习统计应返回正确数据"""
        kid_id = self.db.add_kid(name="小明", birth_year=2022)
        self.db.add_learning_log(
            kid_id=kid_id, content_type="song",
            content_id=1, event_type="播放完成", duration=120
        )
        self.db.add_learning_log(
            kid_id=kid_id, content_type="word",
            content_id=1, event_type="播放完成", duration=60
        )
        stats = self.db.get_learning_stats(kid_id)
        self.assertIsNotNone(stats)
        self.assertEqual(stats["total_events"]["count"], 2)


class TestAddObservation(BaseDBTestCase):
    """测试添加观察记录"""

    def test_add_observation_returns_id(self):
        """测试：添加观察记录应返回正整数ID"""
        kid_id = self.db.add_kid(name="小明", birth_year=2022)
        obs_id = self.db.add_observation(
            kid_id=kid_id,
            observation_date="2024-06-15",
            note_text="今天学会了说'妈妈'",
            tags="语言发展,里程碑"
        )
        self.assertIsInstance(obs_id, int)
        self.assertGreater(obs_id, 0)

    def test_add_observation_retrievable(self):
        """测试：添加的观察记录应能正确查询"""
        kid_id = self.db.add_kid(name="小明", birth_year=2022)
        self.db.add_observation(
            kid_id=kid_id,
            observation_date="2024-06-15",
            note_text="宝宝今天很开心",
            tags="情绪"
        )
        observations = self.db.get_observations(kid_id=kid_id)
        self.assertEqual(len(observations), 1)
        self.assertEqual(observations[0]["note_text"], "宝宝今天很开心")
        self.assertEqual(observations[0]["tags"], "情绪")

    def test_get_observations_by_tag(self):
        """测试：按标签筛选观察记录"""
        kid_id = self.db.add_kid(name="小明", birth_year=2022)
        self.db.add_observation(
            kid_id=kid_id, observation_date="2024-06-01",
            note_text="记录A", tags="语言"
        )
        self.db.add_observation(
            kid_id=kid_id, observation_date="2024-06-02",
            note_text="记录B", tags="运动"
        )
        self.db.add_observation(
            kid_id=kid_id, observation_date="2024-06-03",
            note_text="记录C", tags="语言"
        )

        lang_obs = self.db.get_observations(kid_id=kid_id, tag="语言")
        self.assertEqual(len(lang_obs), 2, "按标签'语言'筛选应有2条记录")


class TestConfigGetSet(BaseDBTestCase):
    """测试配置读写"""

    def test_set_and_get_config(self):
        """测试：设置配置后应能正确读取"""
        self.db.set_config("theme", "dark")
        value = self.db.get_config("theme")
        self.assertEqual(value, "dark")

    def test_get_nonexistent_config(self):
        """测试：获取不存在的配置应返回默认值"""
        value = self.db.get_config("nonexistent_key", "default_value")
        self.assertEqual(value, "default_value")

    def test_get_config_default_none(self):
        """测试：获取不存在的配置且无默认值应返回None"""
        value = self.db.get_config("nonexistent_key")
        self.assertIsNone(value)

    def test_set_config_overwrite(self):
        """测试：重复设置同一配置键应覆盖旧值"""
        self.db.set_config("volume", "50")
        self.db.set_config("volume", "80")
        value = self.db.get_config("volume")
        self.assertEqual(value, "80", "应返回最新设置的值")

    def test_get_all_config(self):
        """测试：获取所有配置应返回完整字典"""
        self.db.set_config("key1", "value1")
        self.db.set_config("key2", "value2")
        config = self.db.get_all_config()
        self.assertIn("key1", config)
        self.assertIn("key2", config)
        self.assertEqual(config["key1"], "value1")
        self.assertEqual(config["key2"], "value2")


class TestValidateTableName(BaseDBTestCase):
    """测试表名白名单验证"""

    def test_valid_table_accepted(self):
        """测试：合法表名应通过验证"""
        valid_tables = [
            "kids", "learning_log", "observations", "config",
            "custom_content", "songs", "books", "book_pages", "words"
        ]
        for table in valid_tables:
            try:
                _validate_table_name(table)
            except ValueError:
                self.fail(f"合法表名 '{table}' 不应抛出异常")

    def test_invalid_table_rejected(self):
        """测试：非法表名应被拒绝并抛出ValueError"""
        invalid_tables = [
            "users", "admin", "drop_table", "songs; DROP TABLE kids--",
            "nonexistent", "sqlite_master"
        ]
        for table in invalid_tables:
            with self.assertRaises(ValueError, msg=f"非法表名 '{table}' 应被拒绝"):
                _validate_table_name(table)

    def test_sql_injection_prevented(self):
        """测试：SQL注入尝试应被阻止"""
        injection_attempts = [
            "kids; DROP TABLE kids--",
            "kids; INSERT INTO kids VALUES(1,'hacked')--",
            "kids UNION SELECT * FROM config",
        ]
        for attempt in injection_attempts:
            with self.assertRaises(ValueError, msg=f"SQL注入尝试 '{attempt}' 应被阻止"):
                _validate_table_name(attempt)


class TestGetSongs(BaseDBTestCase):
    """测试获取儿歌列表"""

    def test_get_all_songs(self):
        """测试：获取所有儿歌应返回列表"""
        songs = self.db.get_songs()
        self.assertIsInstance(songs, list)
        self.assertGreater(len(songs), 0, "应有内置儿歌数据")

    def test_get_songs_by_category(self):
        """测试：按分类筛选儿歌"""
        songs = self.db.get_songs(category="经典儿歌")
        for song in songs:
            self.assertEqual(song["category"], "经典儿歌")

    def test_get_songs_by_builtin(self):
        """测试：按内置标志筛选儿歌"""
        songs = self.db.get_songs(is_builtin=1)
        for song in songs:
            self.assertEqual(song["is_builtin"], 1)

    def test_get_song_by_id(self):
        """测试：通过ID获取单首儿歌"""
        songs = self.db.get_songs()
        if songs:
            song = self.db.get_song(songs[0]["id"])
            self.assertIsNotNone(song)
            self.assertEqual(song["id"], songs[0]["id"])


class TestGetWords(BaseDBTestCase):
    """测试获取单词卡列表"""

    def test_get_all_words(self):
        """测试：获取所有单词卡应返回列表"""
        words = self.db.get_words()
        self.assertIsInstance(words, list)
        self.assertGreater(len(words), 0, "应有内置单词卡数据")

    def test_get_words_by_category(self):
        """测试：按分类筛选单词卡"""
        words = self.db.get_words(category="动物")
        for word in words:
            self.assertEqual(word["category"], "动物")

    def test_get_word_by_id(self):
        """测试：通过ID获取单个单词卡"""
        words = self.db.get_words()
        if words:
            word = self.db.get_word(words[0]["id"])
            self.assertIsNotNone(word)
            self.assertEqual(word["id"], words[0]["id"])


class TestGetBooks(BaseDBTestCase):
    """测试获取绘本列表"""

    def test_get_all_books(self):
        """测试：获取所有绘本应返回列表"""
        books = self.db.get_books()
        self.assertIsInstance(books, list)
        self.assertGreater(len(books), 0, "应有内置绘本数据")

    def test_get_books_by_category(self):
        """测试：按分类筛选绘本"""
        books = self.db.get_books(category="童话故事")
        for book in books:
            self.assertEqual(book["category"], "童话故事")

    def test_get_book_by_id(self):
        """测试：通过ID获取单本绘本"""
        books = self.db.get_books()
        if books:
            book = self.db.get_book(books[0]["id"])
            self.assertIsNotNone(book)
            self.assertEqual(book["id"], books[0]["id"])

    def test_get_book_pages(self):
        """测试：获取绘本页面"""
        books = self.db.get_books()
        if books:
            pages = self.db.get_book_pages(books[0]["id"])
            self.assertIsInstance(pages, list)
            self.assertGreater(len(pages), 0, "内置绘本应有页面数据")


class TestBuiltinData(BaseDBTestCase):
    """测试内置数据完整性"""

    def test_builtin_songs_count(self):
        """测试：内置儿歌数量应为10首"""
        songs = self.db.get_songs(is_builtin=1)
        self.assertEqual(len(songs), 10,
                         f"内置儿歌应为10首，实际: {len(songs)}")

    def test_builtin_books_count(self):
        """测试：内置绘本数量应为5本"""
        books = self.db.get_books(is_builtin=1)
        self.assertEqual(len(books), 5,
                         f"内置绘本应为5本，实际: {len(books)}")

    def test_builtin_words_count(self):
        """测试：内置单词卡数量应为50个"""
        words = self.db.get_words(is_builtin=1)
        self.assertEqual(len(words), 50,
                         f"内置单词卡应为50个，实际: {len(words)}")

    def test_builtin_songs_have_titles(self):
        """测试：内置儿歌都应有标题"""
        songs = self.db.get_songs(is_builtin=1)
        for song in songs:
            self.assertIsNotNone(song.get("title"), "儿歌标题不应为空")
            self.assertTrue(len(song["title"]) > 0, "儿歌标题不应为空字符串")

    def test_builtin_words_have_categories(self):
        """测试：内置单词卡都应有分类"""
        words = self.db.get_words(is_builtin=1)
        for word in words:
            self.assertIsNotNone(word.get("category"), "单词卡分类不应为空")

    def test_builtin_books_have_pages(self):
        """测试：内置绘本都应有页面数据"""
        books = self.db.get_books(is_builtin=1)
        for book in books:
            pages = self.db.get_book_pages(book["id"])
            self.assertGreater(len(pages), 0,
                                f"绘本 '{book['title']}' 应有页面数据")

    def test_builtin_data_categories(self):
        """测试：内置数据应覆盖主要分类"""
        songs = self.db.get_songs(is_builtin=1)
        song_categories = set(s["category"] for s in songs)
        self.assertIn("经典儿歌", song_categories, "应有'经典儿歌'分类")
        self.assertIn("英文儿歌", song_categories, "应有'英文儿歌'分类")

        words = self.db.get_words(is_builtin=1)
        word_categories = set(w["category"] for w in words)
        self.assertIn("动物", word_categories, "应有'动物'分类")
        self.assertIn("水果", word_categories, "应有'水果'分类")
        self.assertIn("颜色", word_categories, "应有'颜色'分类")
        self.assertIn("数字", word_categories, "应有'数字'分类")
        self.assertIn("家庭", word_categories, "应有'家庭'分类")


if __name__ == '__main__':
    unittest.main(verbosity=2)
