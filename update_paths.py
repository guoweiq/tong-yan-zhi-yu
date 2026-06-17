# -*- coding: utf-8 -*-
"""
童言稚语播放器 - 数据库资源路径更新脚本
将数据库中所有songs、words、books的资源路径更新为实际生成的图片和音频路径
"""

import os
import sqlite3
from pathlib import Path

# 项目基础路径
BASE_DIR = Path(__file__).parent.resolve()
AUDIO_DIR = BASE_DIR / "assets" / "audio"
IMAGES_DIR = BASE_DIR / "assets" / "images"
DATABASE_PATH = BASE_DIR / "assets" / "data" / "tongyan.db"


def get_db_connection():
    """获取数据库连接"""
    conn = sqlite3.connect(str(DATABASE_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def update_song_paths():
    """更新儿歌音频路径"""
    print("\n[1/3] 更新儿歌音频路径...")
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 获取所有儿歌
    cursor.execute("SELECT id, title FROM songs WHERE is_builtin = 1 ORDER BY id")
    songs = cursor.fetchall()
    
    songs_dir = AUDIO_DIR / "songs"
    song_files = sorted([f for f in os.listdir(songs_dir) if f.endswith('.wav')])
    
    updated = 0
    for idx, song in enumerate(songs):
        song_id = song['id']
        title = song['title']
        
        # 根据ID匹配音频文件
        if idx < len(song_files):
            audio_path = str(songs_dir / song_files[idx])
            cursor.execute(
                "UPDATE songs SET audio_path = ? WHERE id = ?",
                (audio_path, song_id)
            )
            updated += 1
            print(f"  [{song_id}] {title} -> {song_files[idx]}")
        else:
            print(f"  [{song_id}] {title} -> 未找到对应音频文件")
    
    conn.commit()
    conn.close()
    print(f"  已更新 {updated}/{len(songs)} 首儿歌的音频路径")
    return updated


def update_word_paths():
    """更新单词卡图片和音频路径"""
    print("\n[2/3] 更新单词卡图片和音频路径...")
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 获取所有单词
    cursor.execute("SELECT id, word, category FROM words WHERE is_builtin = 1 ORDER BY id")
    words = cursor.fetchall()
    
    wordcards_dir = IMAGES_DIR / "wordcards"
    words_audio_dir = AUDIO_DIR / "words"
    
    # 获取所有图片和音频文件
    image_files = [f for f in os.listdir(wordcards_dir) if f.endswith('.png')]
    audio_files = sorted([f for f in os.listdir(words_audio_dir) if f.endswith('.wav')])
    
    updated = 0
    for idx, word in enumerate(words):
        word_id = word['id']
        word_text = word['word']
        category = word['category']
        
        # 构建图片文件名模式
        image_pattern = f"wordcard_{category}_{word_text}.png"
        image_path = None
        for img_file in image_files:
            if img_file == image_pattern:
                image_path = str(wordcards_dir / img_file)
                break
        
        # 构建音频路径
        audio_path = None
        if idx < len(audio_files):
            audio_path = str(words_audio_dir / audio_files[idx])
        
        # 更新数据库
        if image_path or audio_path:
            if image_path and audio_path:
                cursor.execute(
                    "UPDATE words SET image_path = ?, audio_path = ? WHERE id = ?",
                    (image_path, audio_path, word_id)
                )
            elif image_path:
                cursor.execute(
                    "UPDATE words SET image_path = ? WHERE id = ?",
                    (image_path, word_id)
                )
            elif audio_path:
                cursor.execute(
                    "UPDATE words SET audio_path = ? WHERE id = ?",
                    (audio_path, word_id)
                )
            updated += 1
            print(f"  [{word_id}] {word_text} -> 图片:{bool(image_path)} 音频:{bool(audio_path)}")
        else:
            print(f"  [{word_id}] {word_text} -> 未找到资源文件")
    
    conn.commit()
    conn.close()
    print(f"  已更新 {updated}/{len(words)} 个单词卡的资源路径")
    return updated


def update_book_paths():
    """更新绘本封面图片路径"""
    print("\n[3/3] 更新绘本封面图片路径...")
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 获取所有绘本
    cursor.execute("SELECT id, title FROM books WHERE is_builtin = 1 ORDER BY id")
    books = cursor.fetchall()
    
    bookcovers_dir = IMAGES_DIR / "bookcovers"
    image_files = [f for f in os.listdir(bookcovers_dir) if f.endswith('.png')]
    
    updated = 0
    for idx, book in enumerate(books):
        book_id = book['id']
        title = book['title']
        
        # 构建图片文件名模式
        image_pattern = f"book_{title}.png"
        image_path = None
        for img_file in image_files:
            if img_file == image_pattern:
                image_path = str(bookcovers_dir / img_file)
                break
        
        if image_path:
            # 为绘本添加封面图片路径（新增字段）
            # 先检查是否有cover_image字段，如果没有则跳过
            cursor.execute("PRAGMA table_info(books)")
            columns = [col['name'] for col in cursor.fetchall()]
            
            if 'cover_image' not in columns:
                # 添加cover_image列
                cursor.execute("ALTER TABLE books ADD COLUMN cover_image TEXT")
                print(f"  已添加 cover_image 列到 books 表")
            
            cursor.execute(
                "UPDATE books SET cover_image = ? WHERE id = ?",
                (image_path, book_id)
            )
            updated += 1
            print(f"  [{book_id}] {title} -> {image_pattern}")
        else:
            print(f"  [{book_id}] {title} -> 未找到封面图片")
    
    conn.commit()
    conn.close()
    print(f"  已更新 {updated}/{len(books)} 本绘本的封面路径")
    return updated


def verify_updates():
    """验证更新结果"""
    print("\n" + "=" * 60)
    print("验证更新结果")
    print("=" * 60)
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 检查儿歌
    cursor.execute("SELECT COUNT(*) as count FROM songs WHERE audio_path IS NOT NULL AND audio_path != ''")
    songs_with_audio = cursor.fetchone()['count']
    cursor.execute("SELECT COUNT(*) as count FROM songs")
    total_songs = cursor.fetchone()['count']
    print(f"\n儿歌: {songs_with_audio}/{total_songs} 有音频路径")
    
    # 检查单词卡
    cursor.execute("SELECT COUNT(*) as count FROM words WHERE image_path IS NOT NULL AND image_path != ''")
    words_with_image = cursor.fetchone()['count']
    cursor.execute("SELECT COUNT(*) as count FROM words WHERE audio_path IS NOT NULL AND audio_path != ''")
    words_with_audio = cursor.fetchone()['count']
    cursor.execute("SELECT COUNT(*) as count FROM words")
    total_words = cursor.fetchone()['count']
    print(f"单词卡: {words_with_image}/{total_words} 有图片路径, {words_with_audio}/{total_words} 有音频路径")
    
    # 检查绘本
    cursor.execute("PRAGMA table_info(books)")
    columns = [col['name'] for col in cursor.fetchall()]
    if 'cover_image' in columns:
        cursor.execute("SELECT COUNT(*) as count FROM books WHERE cover_image IS NOT NULL AND cover_image != ''")
        books_with_cover = cursor.fetchone()['count']
        cursor.execute("SELECT COUNT(*) as count FROM books")
        total_books = cursor.fetchone()['count']
        print(f"绘本: {books_with_cover}/{total_books} 有封面路径")
    else:
        print(f"绘本: cover_image 列不存在")
    
    conn.close()


def main():
    print("=" * 60)
    print("童言稚语播放器 - 数据库资源路径更新")
    print("=" * 60)
    
    # 检查数据库是否存在
    if not DATABASE_PATH.exists():
        print(f"\n[错误] 数据库文件不存在: {DATABASE_PATH}")
        print("请先运行应用以初始化数据库")
        return
    
    print(f"\n数据库路径: {DATABASE_PATH}")
    print(f"音频目录: {AUDIO_DIR}")
    print(f"图片目录: {IMAGES_DIR}")
    
    # 执行更新
    songs_updated = update_song_paths()
    words_updated = update_word_paths()
    books_updated = update_book_paths()
    
    # 验证
    verify_updates()
    
    print("\n" + "=" * 60)
    print("资源路径更新完成!")
    print("=" * 60)
    print(f"\n更新统计:")
    print(f"  - 儿歌音频: {songs_updated} 首")
    print(f"  - 单词卡: {words_updated} 个")
    print(f"  - 绘本封面: {books_updated} 本")


if __name__ == "__main__":
    main()
