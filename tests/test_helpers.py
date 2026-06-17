# -*- coding: utf-8 -*-
"""
童言稚语播放器 - 工具函数单元测试
测试 utils/helpers.py 中的各项工具函数
"""

import unittest
import sys
import os
from datetime import datetime

# 将项目根目录添加到系统路径，以便正确导入模块
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from utils.helpers import (
    hash_password,
    format_duration,
    calculate_age,
    safe_filename,
    generate_id,
    validate_file_type,
    format_datetime,
)


class TestHashPassword(unittest.TestCase):
    """测试密码哈希函数"""

    def test_same_password_same_hash(self):
        """测试：相同密码产生相同哈希值"""
        password = "test123"
        hash1 = hash_password(password)
        hash2 = hash_password(password)
        self.assertEqual(hash1, hash2, "相同密码应产生相同的哈希值")

    def test_different_password_different_hash(self):
        """测试：不同密码产生不同哈希值"""
        hash1 = hash_password("password_a")
        hash2 = hash_password("password_b")
        self.assertNotEqual(hash1, hash2, "不同密码应产生不同的哈希值")

    def test_hash_length(self):
        """测试：哈希值长度应为64个字符（SHA256十六进制）"""
        result = hash_password("any_password")
        self.assertEqual(len(result), 64, "SHA256哈希值应为64个字符")

    def test_empty_password(self):
        """测试：空密码也能正常哈希"""
        result = hash_password("")
        self.assertEqual(len(result), 64, "空密码也应产生64字符的哈希值")


class TestFormatDuration(unittest.TestCase):
    """测试时间格式化函数"""

    def test_zero_seconds(self):
        """测试：0秒应格式化为 '00:00'"""
        self.assertEqual(format_duration(0), "00:00")

    def test_ninety_seconds(self):
        """测试：90秒应格式化为 '01:30'"""
        self.assertEqual(format_duration(90), "01:30")

    def test_sixty_minutes(self):
        """测试：3600秒应格式化为 '60:00'"""
        self.assertEqual(format_duration(3600), "60:00")

    def test_single_digit_seconds(self):
        """测试：65秒应格式化为 '01:05'（秒数补零）"""
        self.assertEqual(format_duration(65), "01:05")

    def test_large_value(self):
        """测试：大数值 3661秒应格式化为 '61:01'"""
        self.assertEqual(format_duration(3661), "61:01")


class TestCalculateAge(unittest.TestCase):
    """测试年龄计算函数"""

    def test_birth_year_2020(self):
        """测试：2020年出生，当前年份应为6岁（2026年）"""
        current_year = datetime.now().year
        expected_age = current_year - 2020
        self.assertEqual(calculate_age(2020), expected_age,
                         f"2020年出生应为{expected_age}岁")

    def test_birth_year_2024(self):
        """测试：2024年出生，当前年份应为2岁（2026年）"""
        current_year = datetime.now().year
        expected_age = current_year - 2024
        self.assertEqual(calculate_age(2024), expected_age,
                         f"2024年出生应为{expected_age}岁")

    def test_birth_year_2000(self):
        """测试：2000年出生"""
        current_year = datetime.now().year
        expected_age = current_year - 2000
        self.assertEqual(calculate_age(2000), expected_age)


class TestSafeFilename(unittest.TestCase):
    """测试安全文件名函数"""

    def test_normal_filename_unchanged(self):
        """测试：正常文件名应保持不变"""
        self.assertEqual(safe_filename("小星星.mp3"), "小星星.mp3")
        self.assertEqual(safe_filename("photo.jpg"), "photo.jpg")

    def test_path_traversal_filtered(self):
        """测试：路径遍历字符应被过滤"""
        self.assertEqual(safe_filename("../../etc/passwd"), "etcpasswd")
        self.assertEqual(safe_filename("..\\windows\\system"), "windowssystem")

    def test_special_chars_filtered(self):
        """测试：特殊字符应被过滤"""
        self.assertEqual(safe_filename('file<>:"|?*name.txt'), "filename.txt")
        self.assertEqual(safe_filename("test/file\\name"), "testfilename")

    def test_empty_filename_returns_unnamed(self):
        """测试：空文件名应返回 'unnamed'"""
        self.assertEqual(safe_filename(""), "unnamed")
        self.assertEqual(safe_filename("   "), "unnamed")
        self.assertEqual(safe_filename(None), "unnamed")

    def test_only_dots_returns_unnamed(self):
        """测试：仅包含点号的文件名应返回 'unnamed'"""
        self.assertEqual(safe_filename("..."), "unnamed")
        self.assertEqual(safe_filename(" . . "), "unnamed")


class TestGenerateId(unittest.TestCase):
    """测试ID生成函数"""

    def test_uniqueness(self):
        """测试：多次生成的ID应互不相同"""
        ids = [generate_id() for _ in range(100)]
        unique_ids = set(ids)
        self.assertEqual(len(unique_ids), 100, "生成的100个ID应全部唯一")

    def test_non_empty(self):
        """测试：生成的ID不应为空"""
        result = generate_id()
        self.assertTrue(len(result) > 0, "生成的ID不应为空字符串")

    def test_id_format(self):
        """测试：ID应包含时间戳部分和随机部分"""
        result = generate_id()
        # 格式：YYYYMMDDHHMMSSffffff + 8位随机十六进制
        self.assertTrue(len(result) >= 20, "ID长度应至少为20个字符")

    def test_no_collision_rapid(self):
        """测试：快速连续生成的ID不应冲突"""
        id1 = generate_id()
        id2 = generate_id()
        self.assertNotEqual(id1, id2, "连续生成的两个ID不应相同")


class TestValidateFileType(unittest.TestCase):
    """测试文件类型验证函数"""

    def test_mp3_accepted(self):
        """测试：mp3文件应通过音频类型验证"""
        self.assertTrue(validate_file_type("song.mp3", "audio"))

    def test_wav_accepted(self):
        """测试：wav文件应通过音频类型验证"""
        self.assertTrue(validate_file_type("sound.wav", "audio"))

    def test_ogg_accepted(self):
        """测试：ogg文件应通过音频类型验证"""
        self.assertTrue(validate_file_type("audio.ogg", "audio"))

    def test_exe_rejected(self):
        """测试：exe文件应被拒绝"""
        self.assertFalse(validate_file_type("program.exe", "audio"))

    def test_png_accepted_as_image(self):
        """测试：png文件应通过图片类型验证"""
        self.assertTrue(validate_file_type("photo.png", "image"))

    def test_jpg_accepted_as_image(self):
        """测试：jpg文件应通过图片类型验证"""
        self.assertTrue(validate_file_type("photo.jpg", "image"))

    def test_mp3_rejected_as_image(self):
        """测试：mp3文件不应通过图片类型验证"""
        self.assertFalse(validate_file_type("song.mp3", "image"))

    def test_unknown_type_rejected(self):
        """测试：未知文件类型应被拒绝"""
        self.assertFalse(validate_file_type("file.xyz", "audio"))
        self.assertFalse(validate_file_type("file.xyz", "image"))

    def test_case_insensitive(self):
        """测试：文件扩展名大小写不敏感"""
        self.assertTrue(validate_file_type("SONG.MP3", "audio"))
        self.assertTrue(validate_file_type("Photo.PNG", "image"))


class TestFormatDatetime(unittest.TestCase):
    """测试日期时间格式化函数"""

    def test_default_format(self):
        """测试：默认格式应为 'YYYY-MM-DD HH:MM:SS'"""
        dt = datetime(2024, 6, 15, 10, 30, 45)
        result = format_datetime(dt)
        self.assertEqual(result, "2024-06-15 10:30:45")

    def test_custom_format(self):
        """测试：自定义格式字符串"""
        dt = datetime(2024, 6, 15, 10, 30, 45)
        result = format_datetime(dt, "%Y/%m/%d")
        self.assertEqual(result, "2024/06/15")

    def test_none_uses_current_time(self):
        """测试：传入None时应使用当前时间"""
        result = format_datetime(None)
        # 验证返回值不为空且格式正确
        self.assertIsNotNone(result)
        self.assertEqual(len(result), 19, "默认格式长度应为19个字符")

    def test_date_only_format(self):
        """测试：仅日期格式"""
        dt = datetime(2024, 1, 5, 0, 0, 0)
        result = format_datetime(dt, "%Y年%m月%d日")
        self.assertEqual(result, "2024年01月05日")


if __name__ == '__main__':
    unittest.main(verbosity=2)
