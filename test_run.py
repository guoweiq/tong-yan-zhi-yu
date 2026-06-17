# -*- coding: utf-8 -*-
"""
童言稚语播放器 - 测试运行脚本
用于快速测试数据库和基本功能
"""

import sys
import os

# 确保可以导入项目模块
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.db_manager import DBManager
from config import VERSION, APP_NAME, DATABASE_PATH, CONTENT_CATEGORIES
from utils.helpers import hash_password, calculate_age


def test_database():
    """测试数据库连接和基本操作"""
    print("\n" + "=" * 60)
    print("测试数据库")
    print("=" * 60)
    
    try:
        db = DBManager()
        print("[OK] 数据库连接成功")
        print(f"[INFO] 数据库路径: {DATABASE_PATH}")
        
        # 测试查询
        kids = db.get_all_kids()
        print(f"[OK] 幼儿档案数量: {len(kids)}")
        
        songs = db.get_songs()
        print(f"[OK] 儿歌数量: {len(songs)}")
        
        books = db.get_books()
        print(f"[OK] 绘本数量: {len(books)}")
        
        words = db.get_words()
        print(f"[OK] 单词卡数量: {len(words)}")
        
        # 检查资源路径
        songs_with_audio = sum(1 for s in songs if s.get('audio_path'))
        print(f"[OK] 有音频的儿歌: {songs_with_audio}/{len(songs)}")
        
        words_with_image = sum(1 for w in words if w.get('image_path'))
        words_with_audio = sum(1 for w in words if w.get('audio_path'))
        print(f"[OK] 有图片的单词卡: {words_with_image}/{len(words)}")
        print(f"[OK] 有音频的单词卡: {words_with_audio}/{len(words)}")
        
        return True
    except Exception as e:
        print(f"[ERROR] 数据库测试失败: {e}")
        return False


def test_helpers():
    """测试工具函数"""
    print("\n" + "=" * 60)
    print("测试工具函数")
    print("=" * 60)
    
    try:
        # 测试密码哈希
        hashed = hash_password("test123")
        print(f"[OK] 密码哈希: {hashed[:16]}...")
        
        # 测试年龄计算
        age = calculate_age(2020)
        print(f"[OK] 年龄计算 (2020年出生): {age}岁")
        
        return True
    except Exception as e:
        print(f"[ERROR] 工具函数测试失败: {e}")
        return False


def test_config():
    """测试配置文件"""
    print("\n" + "=" * 60)
    print("测试配置文件")
    print("=" * 60)
    
    try:
        print(f"[OK] 应用名称: {APP_NAME}")
        print(f"[OK] 版本: {VERSION}")
        print(f"[OK] 数据库路径: {DATABASE_PATH}")
        print(f"[OK] 内容分类: {list(CONTENT_CATEGORIES.keys())}")
        
        return True
    except Exception as e:
        print(f"[ERROR] 配置测试失败: {e}")
        return False


def test_resources():
    """测试资源文件"""
    print("\n" + "=" * 60)
    print("测试资源文件")
    print("=" * 60)
    
    try:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        
        # 检查音频文件
        audio_dir = os.path.join(base_dir, "assets", "audio")
        songs_dir = os.path.join(audio_dir, "songs")
        words_dir = os.path.join(audio_dir, "words")
        
        if os.path.exists(songs_dir):
            song_files = [f for f in os.listdir(songs_dir) if f.endswith('.wav')]
            print(f"[OK] 儿歌音频文件: {len(song_files)} 个")
        else:
            print(f"[WARN] 儿歌音频目录不存在: {songs_dir}")
        
        if os.path.exists(words_dir):
            word_files = [f for f in os.listdir(words_dir) if f.endswith('.wav')]
            print(f"[OK] 单词音频文件: {len(word_files)} 个")
        else:
            print(f"[WARN] 单词音频目录不存在: {words_dir}")
        
        # 检查图片文件
        images_dir = os.path.join(base_dir, "assets", "images")
        wordcards_dir = os.path.join(images_dir, "wordcards")
        bookcovers_dir = os.path.join(images_dir, "bookcovers")
        
        if os.path.exists(wordcards_dir):
            wordcard_files = [f for f in os.listdir(wordcards_dir) if f.endswith('.png')]
            print(f"[OK] 单词卡图片: {len(wordcard_files)} 个")
        else:
            print(f"[WARN] 单词卡图片目录不存在: {wordcards_dir}")
        
        if os.path.exists(bookcovers_dir):
            bookcover_files = [f for f in os.listdir(bookcovers_dir) if f.endswith('.png')]
            print(f"[OK] 绘本封面图片: {len(bookcover_files)} 个")
        else:
            print(f"[WARN] 绘本封面目录不存在: {bookcovers_dir}")
        
        return True
    except Exception as e:
        print(f"[ERROR] 资源文件测试失败: {e}")
        return False


def test_crud():
    """测试CRUD操作"""
    print("\n" + "=" * 60)
    print("测试CRUD操作")
    print("=" * 60)
    
    try:
        db = DBManager()
        
        # 测试添加幼儿
        kid_id = db.add_kid(name="测试宝贝", nickname="小测试", birth_year=2021)
        print(f"[OK] 添加幼儿成功, ID: {kid_id}")
        
        # 测试查询
        kid = db.get_kid(kid_id)
        print(f"[OK] 查询幼儿成功: {kid['name']}")
        
        # 测试更新
        db.update_kid(kid_id, {"nickname": "更新后的昵称"})
        kid_updated = db.get_kid(kid_id)
        print(f"[OK] 更新幼儿成功: {kid_updated['nickname']}")
        
        # 测试添加学习记录
        log_id = db.add_learning_log(
            kid_id=kid_id,
            content_type="songs",
            content_id=1,
            event_type="播放开始",
            duration=60
        )
        print(f"[OK] 添加学习记录成功, ID: {log_id}")
        
        # 测试添加观察记录
        obs_id = db.add_observation(
            kid_id=kid_id,
            observation_date="2024-01-01",
            note_text="这是一个测试备注",
            tags="测试, 成长"
        )
        print(f"[OK] 添加观察记录成功, ID: {obs_id}")
        
        # 测试配置
        db.set_config("test_key", "test_value")
        value = db.get_config("test_key")
        print(f"[OK] 配置读写成功: {value}")
        
        # 清理测试数据
        db.delete("learning_log", "kid_id = ?", (kid_id,))
        db.delete("observations", "kid_id = ?", (kid_id,))
        db.delete_kid(kid_id)
        db.delete("config", "key = ?", ("test_key",))
        print("[OK] 测试数据清理完成")
        
        return True
    except Exception as e:
        print(f"[ERROR] CRUD测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    print("=" * 60)
    print(f"{APP_NAME} - 测试运行脚本")
    print(f"版本: {VERSION}")
    print("=" * 60)
    
    results = []
    
    results.append(("配置测试", test_config()))
    results.append(("数据库测试", test_database()))
    results.append(("工具函数测试", test_helpers()))
    results.append(("资源文件测试", test_resources()))
    results.append(("CRUD操作测试", test_crud()))
    
    print("\n" + "=" * 60)
    print("测试结果汇总")
    print("=" * 60)
    
    for name, result in results:
        status = "通过" if result else "失败"
        icon = "OK" if result else "FAIL"
        print(f"  [{icon}] {name}: {status}")
    
    total = len(results)
    passed = sum(1 for _, r in results if r)
    
    print(f"\n总计: {passed}/{total} 项测试通过")
    
    if passed == total:
        print("\n所有测试通过！项目运行正常。")
        return 0
    else:
        print(f"\n有 {total - passed} 项测试失败，请检查相关问题。")
        return 1


if __name__ == "__main__":
    sys.exit(main())
