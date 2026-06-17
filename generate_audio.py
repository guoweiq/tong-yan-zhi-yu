# -*- coding: utf-8 -*-
"""
童言稚语播放器 - 示例音频生成脚本
使用wave库生成WAV格式的丰富示例音频
为儿歌生成不同旋律，为单词生成不同音高的提示音

版本: v1.5.3
"""

import os
import wave
import struct
import math

from utils.logger import log_info, log_error

# 基础路径
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
AUDIO_DIR = os.path.join(BASE_DIR, "assets", "audio")
SONGS_DIR = os.path.join(AUDIO_DIR, "songs")
WORDS_DIR = os.path.join(AUDIO_DIR, "words")

# 确保目录存在
os.makedirs(SONGS_DIR, exist_ok=True)
os.makedirs(WORDS_DIR, exist_ok=True)

# ==================== 音符频率映射 ====================
NOTE_FREQS = {
    'C3': 130.81, 'D3': 146.83, 'E3': 164.81, 'F3': 174.61, 'G3': 196.00, 'A3': 220.00, 'B3': 246.94,
    'C4': 261.63, 'D4': 293.66, 'E4': 329.63, 'F4': 349.23, 'G4': 392.00, 'A4': 440.00, 'B4': 493.88,
    'C5': 523.25, 'D5': 587.33, 'E5': 659.25, 'F5': 698.46, 'G5': 783.99, 'A5': 880.00, 'B5': 987.77,
    'C6': 1046.50, 'D6': 1174.66, 'REST': 0,
}


def generate_tone(filename, duration=3.0, freq=440, sample_rate=44100, volume=0.5, waveform="sine"):
    """
    生成单音提示音WAV文件
    
    参数:
        filename: 输出文件路径
        duration: 音频时长（秒）
        freq: 基础频率（Hz）
        sample_rate: 采样率
        volume: 音量（0.0-1.0）
        waveform: 波形类型 sine/square/triangle
    """
    num_samples = int(duration * sample_rate)
    audio_data = []
    
    for i in range(num_samples):
        t = i / sample_rate
        
        if waveform == "sine":
            sample = math.sin(2 * math.pi * freq * t)
        elif waveform == "square":
            sample = 1.0 if math.sin(2 * math.pi * freq * t) >= 0 else -1.0
        elif waveform == "triangle":
            sample = 2.0 / math.pi * math.asin(math.sin(2 * math.pi * freq * t))
        else:
            sample = math.sin(2 * math.pi * freq * t)
        
        # 添加轻微颤音效果
        vibrato = math.sin(2 * math.pi * 5 * t) * 2
        if waveform == "sine":
            sample = math.sin(2 * math.pi * (freq + vibrato) * t)
        
        # 淡入淡出
        fade_duration = 0.1
        fade_samples = int(fade_duration * sample_rate)
        if i < fade_samples:
            sample *= (i / fade_samples)
        elif i > num_samples - fade_samples:
            sample *= ((num_samples - i) / fade_samples)
        
        sample *= volume
        sample_int = int(sample * 32767)
        sample_int = max(-32768, min(32767, sample_int))
        audio_data.append(sample_int)
    
    with wave.open(filename, 'w') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        for sample in audio_data:
            wav_file.writeframes(struct.pack('h', sample))
    
    return filename


def generate_melody(filename, notes, tempo=120, sample_rate=44100, volume=0.5):
    """
    生成旋律WAV文件
    
    参数:
        filename: 输出文件路径
        notes: 音符列表 [(频率, 时长秒), ...]
        tempo: 速度（BPM）
        sample_rate: 采样率
        volume: 音量
    """
    audio_data = []
    
    for freq, duration in notes:
        num_samples = int(duration * sample_rate)
        for i in range(num_samples):
            t = i / sample_rate
            if freq > 0:
                # 使用正弦波 + 轻微泛音使音色更丰富
                sample = math.sin(2 * math.pi * freq * t)
                # 添加二次泛音
                sample += 0.15 * math.sin(2 * math.pi * freq * 2 * t)
                # 添加三次泛音
                sample += 0.08 * math.sin(2 * math.pi * freq * 3 * t)
                
                # 淡入淡出
                fade = min(1.0, 15 * t, 15 * (duration - t))
                sample *= fade
            else:
                sample = 0
            
            sample *= volume
            sample_int = int(sample * 32767)
            sample_int = max(-32768, min(32767, sample_int))
            audio_data.append(sample_int)
    
    with wave.open(filename, 'w') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        for sample in audio_data:
            wav_file.writeframes(struct.pack('h', sample))
    
    total_duration = sum(d for _, d in notes)
    return filename


def note_sequence(notes_str, beat_duration=0.5):
    """
    将音符字符串转换为音符列表
    例如: "C4 D4 E4 F4 G4" -> [(261.63, 0.5), ...]
    """
    result = []
    for note in notes_str.split():
        if note in NOTE_FREQS:
            result.append((NOTE_FREQS[note], beat_duration))
    return result


def generate_rich_song(filename, melody_notes, bass_notes=None, tempo=120, duration=15.0):
    """
    生成更丰富的儿歌音频（带低音伴奏）
    
    参数:
        filename: 输出文件路径
        melody_notes: 主旋律音符列表 [(freq, duration), ...]
        bass_notes: 低音伴奏音符列表
        tempo: 速度
        duration: 总时长
    """
    sample_rate = 44100
    total_samples = int(duration * sample_rate)
    audio_data = [0.0] * total_samples
    
    # 生成主旋律
    current_sample = 0
    for freq, note_duration in melody_notes:
        num_samples = int(note_duration * sample_rate)
        for i in range(num_samples):
            if current_sample + i >= total_samples:
                break
            t = i / sample_rate
            if freq > 0:
                sample = math.sin(2 * math.pi * freq * t)
                sample += 0.12 * math.sin(2 * math.pi * freq * 2 * t)
                fade = min(1.0, 20 * t, 20 * (note_duration - t))
                sample *= fade * 0.5
                audio_data[current_sample + i] += sample
        current_sample += num_samples
    
    # 生成低音伴奏（如果提供）
    if bass_notes:
        current_sample = 0
        for freq, note_duration in bass_notes:
            num_samples = int(note_duration * sample_rate)
            for i in range(num_samples):
                if current_sample + i >= total_samples:
                    break
                t = i / sample_rate
                if freq > 0:
                    sample = math.sin(2 * math.pi * freq * t)
                    sample += 0.1 * math.sin(2 * math.pi * freq * 2 * t)
                    fade = min(1.0, 10 * t, 10 * (note_duration - t))
                    sample *= fade * 0.25
                    audio_data[current_sample + i] += sample
            current_sample += num_samples
    
    # 转换为16位整数并写入文件
    with wave.open(filename, 'w') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        for sample in audio_data:
            sample_int = int(max(-1.0, min(1.0, sample)) * 32767)
            wav_file.writeframes(struct.pack('h', sample_int))
    
    return filename


def main():
    log_info("开始生成示例音频文件", module="audio")
    print("=" * 60)
    print("童言稚语播放器 - 生成示例音频文件")
    print("=" * 60)
    
    # ========== 1. 生成10首儿歌音频（不同旋律）==========
    print("\n[1/2] 生成儿歌音频 (10首)...")
    
    songs = [
        {
            "title": "小星星",
            "melody": "C4 C4 G4 G4 A4 A4 G4 F4 F4 E4 E4 D4 D4 C4",
            "bass": "C3 G3 C3 G3 F3 C3 F3 C3 G3 C3 G3 C3",
            "duration": 15.0,
        },
        {
            "title": "两只老虎",
            "melody": "C4 D4 E4 C4 C4 D4 E4 C4 E4 F4 G4 E4 F4 G4",
            "bass": "C3 G3 C3 G3 C3 G3 C3 G3 C3 G3 C3 G3",
            "duration": 12.0,
        },
        {
            "title": "拔萝卜",
            "melody": "G4 G4 G4 E4 D4 C4 G4 G4 G4 E4 D4 C4",
            "bass": "C3 G3 C3 G3 C3 G3 C3 G3 C3 G3 C3 G3",
            "duration": 12.0,
        },
        {
            "title": "小兔子乖乖",
            "melody": "C4 D4 E4 C4 E4 D4 C4 D4 E4 C4 G4 C4",
            "bass": "C3 G3 C3 G3 C3 G3 C3 G3 C3 G3 C3 G3",
            "duration": 12.0,
        },
        {
            "title": "找朋友",
            "melody": "C4 C4 D4 E4 E4 D4 E4 G4 G4 E4 D4 C4",
            "bass": "C3 G3 C3 G3 C3 G3 C3 G3 C3 G3 C3 G3",
            "duration": 10.0,
        },
        {
            "title": "Baby Shark",
            "melody": "C4 C4 E4 E4 G4 G4 E4 D4 D4 C4 C4 G4 G4 E4 E4 C4",
            "bass": "C3 G3 C3 G3 C3 G3 C3 G3 C3 G3 C3 G3",
            "duration": 15.0,
        },
        {
            "title": "Wheels on the Bus",
            "melody": "C4 E4 G4 G4 E4 C4 G4 G4 E4 C4 D4 E4 D4 C4",
            "bass": "C3 G3 C3 G3 C3 G3 C3 G3 C3 G3 C3 G3",
            "duration": 15.0,
        },
        {
            "title": "Five Little Monkeys",
            "melody": "C4 E4 G4 E4 C4 E4 G4 G4 E4 D4 C4 D4 C4",
            "bass": "C3 G3 C3 G3 C3 G3 C3 G3 C3 G3 C3 G3",
            "duration": 12.0,
        },
        {
            "title": "Twinkle Twinkle Little Star",
            "melody": "C4 C4 G4 G4 A4 A4 G4 F4 F4 E4 E4 D4 D4 C4",
            "bass": "C3 G3 C3 G3 F3 C3 F3 C3 G3 C3 G3 C3",
            "duration": 15.0,
        },
        {
            "title": "Old MacDonald Had a Farm",
            "melody": "C4 C4 C4 G4 A4 A4 G4 E4 E4 D4 D4 C4 G4 G4 C4",
            "bass": "C3 G3 C3 G3 C3 G3 C3 G3 C3 G3 C3 G3",
            "duration": 15.0,
        },
    ]
    
    for idx, song in enumerate(songs, 1):
        filename = os.path.join(SONGS_DIR, f"song_{idx:02d}_{song['title']}.wav")
        
        # 解析旋律音符
        melody = note_sequence(song['melody'], beat_duration=0.5)
        
        # 解析低音音符
        bass = None
        if song.get('bass'):
            bass = note_sequence(song['bass'], beat_duration=1.0)
        
        if len(melody) > 3:
            generate_rich_song(filename, melody, bass, duration=song['duration'])
            print(f"  ✅ 已生成: {song['title']} ({song['duration']:.1f}s, {len(melody)}个音符)")
        else:
            generate_tone(filename, duration=song['duration'], freq=440, volume=0.4)
            print(f"  ✅ 已生成: {song['title']} ({song['duration']:.1f}s, 简单音调)")
    
    # ========== 2. 生成50个单词音频（不同音高和波形）==========
    print("\n[2/2] 生成单词音频 (50个)...")
    
    words = [
        # 动物类（10个）- 使用不同波形
        ("猫", "Cat", 600, "sine"), ("狗", "Dog", 550, "triangle"),
        ("鸟", "Bird", 700, "sine"), ("鱼", "Fish", 500, "square"),
        ("兔子", "Rabbit", 650, "sine"), ("大象", "Elephant", 400, "triangle"),
        ("狮子", "Lion", 450, "square"), ("熊猫", "Panda", 580, "sine"),
        ("猴子", "Monkey", 620, "triangle"), ("熊", "Bear", 480, "sine"),
        # 水果类（10个）
        ("苹果", "Apple", 520, "sine"), ("香蕉", "Banana", 560, "triangle"),
        ("橙子", "Orange", 540, "sine"), ("葡萄", "Grape", 640, "square"),
        ("草莓", "Strawberry", 680, "sine"), ("西瓜", "Watermelon", 420, "triangle"),
        ("梨", "Pear", 590, "sine"), ("桃子", "Peach", 610, "triangle"),
        ("樱桃", "Cherry", 670, "sine"), ("柠檬", "Lemon", 630, "square"),
        # 颜色类（10个）
        ("红色", "Red", 660, "sine"), ("蓝色", "Blue", 460, "triangle"),
        ("黄色", "Yellow", 720, "sine"), ("绿色", "Green", 510, "square"),
        ("紫色", "Purple", 570, "sine"), ("橙色", "Orange", 530, "triangle"),
        ("粉色", "Pink", 690, "sine"), ("黑色", "Black", 350, "square"),
        ("白色", "White", 740, "sine"), ("棕色", "Brown", 470, "triangle"),
        # 数字类（10个）
        ("一", "One", 500, "sine"), ("二", "Two", 550, "triangle"),
        ("三", "Three", 600, "sine"), ("四", "Four", 650, "square"),
        ("五", "Five", 700, "sine"), ("六", "Six", 520, "triangle"),
        ("七", "Seven", 570, "sine"), ("八", "Eight", 620, "square"),
        ("九", "Nine", 670, "sine"), ("十", "Ten", 720, "triangle"),
        # 家庭类（10个）
        ("爸爸", "Dad", 480, "sine"), ("妈妈", "Mom", 560, "triangle"),
        ("爷爷", "Grandpa", 420, "sine"), ("奶奶", "Grandma", 440, "square"),
        ("哥哥", "Brother", 580, "sine"), ("姐姐", "Sister", 600, "triangle"),
        ("弟弟", "Younger Brother", 540, "sine"), ("妹妹", "Younger Sister", 620, "square"),
        ("宝宝", "Baby", 700, "sine"), ("家庭", "Family", 460, "triangle"),
    ]
    
    for idx, (word_cn, word_en, freq, waveform) in enumerate(words, 1):
        filename = os.path.join(WORDS_DIR, f"word_{idx:02d}_{word_cn}.wav")
        generate_tone(filename, duration=2.0, freq=freq, volume=0.3, waveform=waveform)
    
    print(f"  ✅ 已生成 {len(words)} 个单词音频")
    
    # 统计
    print("\n" + "=" * 60)
    print("所有音频生成完成!")
    print("=" * 60)
    
    song_files = [f for f in os.listdir(SONGS_DIR) if f.endswith('.wav')]
    word_files = [f for f in os.listdir(WORDS_DIR) if f.endswith('.wav')]
    print(f"\n儿歌音频: {SONGS_DIR} ({len(song_files)}首)")
    print(f"单词音频: {WORDS_DIR} ({len(word_files)}个)")
    
    log_info(f"音频生成完成: {len(song_files)}首儿歌, {len(word_files)}个单词", module="audio")


if __name__ == "__main__":
    main()
