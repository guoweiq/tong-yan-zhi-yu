# -*- coding: utf-8 -*-
"""
童言稚语播放器 - 配置模块单元测试
测试 config.py 中的全局配置项
"""

import unittest
import sys
import os
from pathlib import Path

# 将项目根目录添加到系统路径，以便正确导入模块
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import config


class TestVersion(unittest.TestCase):
    """测试版本号配置"""

    def test_version_value(self):
        """测试：版本号应为 v1.6.0"""
        self.assertEqual(config.VERSION, "v1.6.0",
                         f"版本号应为 v1.6.0，实际: {config.VERSION}")

    def test_version_format(self):
        """测试：版本号应以 'v' 开头"""
        self.assertTrue(config.VERSION.startswith("v"),
                        "版本号应以 'v' 开头")


class TestAppName(unittest.TestCase):
    """测试应用名称配置"""

    def test_app_name(self):
        """测试：应用名称应为 '童言稚语播放器'"""
        self.assertEqual(config.APP_NAME, "童言稚语播放器",
                         f"应用名称应为 '童言稚语播放器'，实际: {config.APP_NAME}")

    def test_app_name_not_empty(self):
        """测试：应用名称不应为空"""
        self.assertTrue(len(config.APP_NAME) > 0, "应用名称不应为空")


class TestDatabasePath(unittest.TestCase):
    """测试数据库路径配置"""

    def test_database_path_exists(self):
        """测试：数据库路径应存在（或其父目录存在）"""
        db_path = Path(config.DATABASE_PATH)
        # 数据库文件本身可能不存在（首次运行时），但路径配置应有效
        self.assertIsNotNone(config.DATABASE_PATH, "数据库路径不应为None")
        # 路径应有父目录
        self.assertIsNotNone(db_path.parent, "数据库路径应有父目录")

    def test_database_path_type(self):
        """测试：数据库路径应为Path对象"""
        self.assertIsInstance(config.DATABASE_PATH, Path,
                              "DATABASE_PATH 应为 Path 对象")

    def test_database_path_suffix(self):
        """测试：数据库文件扩展名应为 .db"""
        self.assertEqual(config.DATABASE_PATH.suffix, ".db",
                         "数据库文件扩展名应为 .db")


class TestContentCategories(unittest.TestCase):
    """测试内容分类配置"""

    def test_songs_categories(self):
        """测试：儿歌分类应包含4个分类"""
        categories = config.CONTENT_CATEGORIES.get("songs", [])
        self.assertEqual(len(categories), 4,
                         f"儿歌分类应为4个，实际: {len(categories)}")
        self.assertIn("经典儿歌", categories)
        self.assertIn("英文儿歌", categories)
        self.assertIn("睡前音乐", categories)
        self.assertIn("律动歌曲", categories)

    def test_books_categories(self):
        """测试：绘本分类应包含4个分类"""
        categories = config.CONTENT_CATEGORIES.get("books", [])
        self.assertEqual(len(categories), 4,
                         f"绘本分类应为4个，实际: {len(categories)}")
        self.assertIn("童话故事", categories)
        self.assertIn("科普绘本", categories)
        self.assertIn("国学经典", categories)
        self.assertIn("英文绘本", categories)

    def test_words_categories(self):
        """测试：单词卡分类应包含7个分类"""
        categories = config.CONTENT_CATEGORIES.get("words", [])
        self.assertEqual(len(categories), 7,
                         f"单词卡分类应为7个，实际: {len(categories)}")
        expected = {"动物", "水果", "颜色", "数字", "交通工具", "日常用品", "家庭"}
        self.assertEqual(set(categories), expected)

    def test_themes_categories(self):
        """测试：主题分类应包含5个分类"""
        categories = config.CONTENT_CATEGORIES.get("themes", [])
        self.assertEqual(len(categories), 5,
                         f"主题分类应为5个，实际: {len(categories)}")
        self.assertIn("启蒙认知", categories)
        self.assertIn("语言发展", categories)
        self.assertIn("数学思维", categories)
        self.assertIn("艺术创造", categories)
        self.assertIn("科学探索", categories)

    def test_content_categories_completeness(self):
        """测试：内容分类应覆盖4种内容类型"""
        expected_types = {"songs", "books", "words", "themes"}
        actual_types = set(config.CONTENT_CATEGORIES.keys())
        self.assertEqual(actual_types, expected_types,
                         f"内容分类应覆盖 {expected_types}，实际: {actual_types}")


class TestFileSizeLimits(unittest.TestCase):
    """测试文件大小限制配置"""

    def test_mp3_size_limit(self):
        """测试：MP3文件大小限制应为5MB"""
        limit = config.FILE_SIZE_LIMIT.get("mp3")
        self.assertIsNotNone(limit, "MP3大小限制不应为None")
        self.assertEqual(limit, 5 * 1024 * 1024,
                         f"MP3限制应为5MB，实际: {limit} 字节")

    def test_image_size_limit(self):
        """测试：图片文件大小限制应为2MB"""
        limit = config.FILE_SIZE_LIMIT.get("image")
        self.assertIsNotNone(limit, "图片大小限制不应为None")
        self.assertEqual(limit, 2 * 1024 * 1024,
                         f"图片限制应为2MB，实际: {limit} 字节")

    def test_file_size_limit_is_dict(self):
        """测试：文件大小限制应为字典类型"""
        self.assertIsInstance(config.FILE_SIZE_LIMIT, dict,
                              "FILE_SIZE_LIMIT 应为字典类型")


class TestPasswordSalt(unittest.TestCase):
    """测试密码盐值配置"""

    def test_default_salt_exists(self):
        """测试：密码盐值不应为空"""
        self.assertTrue(len(config.PASSWORD_SALT) > 0,
                        "密码盐值不应为空字符串")

    def test_default_salt_is_string(self):
        """测试：密码盐值应为字符串类型"""
        self.assertIsInstance(config.PASSWORD_SALT, str,
                              "PASSWORD_SALT 应为字符串类型")

    def test_salt_from_env(self):
        """测试：通过环境变量设置自定义盐值"""
        # 保存原始环境变量值
        original_value = os.environ.get("TONGYAN_PASSWORD_SALT")

        try:
            # 设置自定义环境变量
            test_salt = "my_custom_test_salt_12345"
            os.environ["TONGYAN_PASSWORD_SALT"] = test_salt

            # 重新导入config模块以获取新值
            import importlib
            importlib.reload(config)

            self.assertEqual(config.PASSWORD_SALT, test_salt,
                             "应使用环境变量中的自定义盐值")
        finally:
            # 恢复原始环境变量
            if original_value is not None:
                os.environ["TONGYAN_PASSWORD_SALT"] = original_value
            elif "TONGYAN_PASSWORD_SALT" in os.environ:
                del os.environ["TONGYAN_PASSWORD_SALT"]

            # 重新加载config恢复默认值
            import importlib
            importlib.reload(config)


class TestSupportedFileTypes(unittest.TestCase):
    """测试支持的文件类型配置"""

    def test_audio_types(self):
        """测试：支持的音频类型应包含 mp3, wav, ogg"""
        audio_types = config.SUPPORTED_AUDIO_TYPES
        self.assertIn(".mp3", audio_types)
        self.assertIn(".wav", audio_types)
        self.assertIn(".ogg", audio_types)

    def test_image_types(self):
        """测试：支持的图片类型应包含 png, jpg, jpeg, gif, webp"""
        image_types = config.SUPPORTED_IMAGE_TYPES
        self.assertIn(".png", image_types)
        self.assertIn(".jpg", image_types)
        self.assertIn(".jpeg", image_types)
        self.assertIn(".gif", image_types)
        self.assertIn(".webp", image_types)

    def test_audio_types_have_dot_prefix(self):
        """测试：音频类型扩展名应以点号开头"""
        for ext in config.SUPPORTED_AUDIO_TYPES:
            self.assertTrue(ext.startswith("."),
                            f"音频扩展名 '{ext}' 应以点号开头")

    def test_image_types_have_dot_prefix(self):
        """测试：图片类型扩展名应以点号开头"""
        for ext in config.SUPPORTED_IMAGE_TYPES:
            self.assertTrue(ext.startswith("."),
                            f"图片扩展名 '{ext}' 应以点号开头")


if __name__ == '__main__':
    unittest.main(verbosity=2)
