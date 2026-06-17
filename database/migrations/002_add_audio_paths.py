"""
迁移: add_audio_paths
版本: 002
描述: 为儿歌和单词卡添加音频路径字段
"""

import sqlite3


def upgrade(conn: sqlite3.Connection):
    """
    升级数据库
    更新songs和words表的音频路径
    """
    cursor = conn.cursor()
    
    # 更新儿歌音频路径
    songs = [
        ("assets/audio/songs/song_01_小星星.wav", 1),
        ("assets/audio/songs/song_02_两只老虎.wav", 2),
        ("assets/audio/songs/song_03_拔萝卜.wav", 3),
        ("assets/audio/songs/song_04_小兔子乖乖.wav", 4),
        ("assets/audio/songs/song_05_找朋友.wav", 5),
        ("assets/audio/songs/song_06_Baby Shark.wav", 6),
        ("assets/audio/songs/song_07_Wheels on the Bus.wav", 7),
        ("assets/audio/songs/song_08_Five Little Monkeys.wav", 8),
        ("assets/audio/songs/song_09_Twinkle Twinkle Little Star.wav", 9),
        ("assets/audio/songs/song_10_Old MacDonald Had a Farm.wav", 10),
    ]
    
    for audio_path, song_id in songs:
        cursor.execute(
            "UPDATE songs SET audio_path = ? WHERE id = ?",
            (audio_path, song_id)
        )
    
    # 更新单词音频路径
    words = [
        ("assets/audio/words/word_01_猫.wav", 1),
        ("assets/audio/words/word_02_狗.wav", 2),
        ("assets/audio/words/word_03_鸟.wav", 3),
        ("assets/audio/words/word_04_鱼.wav", 4),
        ("assets/audio/words/word_05_兔子.wav", 5),
        ("assets/audio/words/word_06_大象.wav", 6),
        ("assets/audio/words/word_07_狮子.wav", 7),
        ("assets/audio/words/word_08_熊猫.wav", 8),
        ("assets/audio/words/word_09_猴子.wav", 9),
        ("assets/audio/words/word_10_熊.wav", 10),
        ("assets/audio/words/word_11_苹果.wav", 11),
        ("assets/audio/words/word_12_香蕉.wav", 12),
        ("assets/audio/words/word_13_橙子.wav", 13),
        ("assets/audio/words/word_14_葡萄.wav", 14),
        ("assets/audio/words/word_15_草莓.wav", 15),
        ("assets/audio/words/word_16_西瓜.wav", 16),
        ("assets/audio/words/word_17_梨.wav", 17),
        ("assets/audio/words/word_18_桃子.wav", 18),
        ("assets/audio/words/word_19_樱桃.wav", 19),
        ("assets/audio/words/word_20_柠檬.wav", 20),
        ("assets/audio/words/word_21_红色.wav", 21),
        ("assets/audio/words/word_22_蓝色.wav", 22),
        ("assets/audio/words/word_23_黄色.wav", 23),
        ("assets/audio/words/word_24_绿色.wav", 24),
        ("assets/audio/words/word_25_紫色.wav", 25),
        ("assets/audio/words/word_26_橙色.wav", 26),
        ("assets/audio/words/word_27_粉色.wav", 27),
        ("assets/audio/words/word_28_黑色.wav", 28),
        ("assets/audio/words/word_29_白色.wav", 29),
        ("assets/audio/words/word_30_棕色.wav", 30),
        ("assets/audio/words/word_31_一.wav", 31),
        ("assets/audio/words/word_32_二.wav", 32),
        ("assets/audio/words/word_33_三.wav", 33),
        ("assets/audio/words/word_34_四.wav", 34),
        ("assets/audio/words/word_35_五.wav", 35),
        ("assets/audio/words/word_36_六.wav", 36),
        ("assets/audio/words/word_37_七.wav", 37),
        ("assets/audio/words/word_38_八.wav", 38),
        ("assets/audio/words/word_39_九.wav", 39),
        ("assets/audio/words/word_40_十.wav", 40),
        ("assets/audio/words/word_41_爸爸.wav", 41),
        ("assets/audio/words/word_42_妈妈.wav", 42),
        ("assets/audio/words/word_43_爷爷.wav", 43),
        ("assets/audio/words/word_44_奶奶.wav", 44),
        ("assets/audio/words/word_45_哥哥.wav", 45),
        ("assets/audio/words/word_46_姐姐.wav", 46),
        ("assets/audio/words/word_47_弟弟.wav", 47),
        ("assets/audio/words/word_48_妹妹.wav", 48),
        ("assets/audio/words/word_49_宝宝.wav", 49),
        ("assets/audio/words/word_50_家庭.wav", 50),
    ]
    
    for audio_path, word_id in words:
        cursor.execute(
            "UPDATE words SET audio_path = ? WHERE id = ?",
            (audio_path, word_id)
        )
    
    conn.commit()


def downgrade(conn: sqlite3.Connection):
    """
    降级数据库
    清空音频路径
    """
    cursor = conn.cursor()
    cursor.execute("UPDATE songs SET audio_path = NULL")
    cursor.execute("UPDATE words SET audio_path = NULL")
    conn.commit()
