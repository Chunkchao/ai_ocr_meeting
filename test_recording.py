#!/usr/bin/env python3
"""
测试脚本：测试录音和处理功能
"""

import time
from config_manager import ConfigManager
from audio_recorder import AudioRecorder
from speech_recognizer import SpeechRecognizer
from meeting_summary_generator import MeetingSummaryGenerator

print("=== 测试录音和处理功能 ===")

# 初始化配置
config = ConfigManager()

# 初始化录音器
recorder = AudioRecorder(config)

# 开始录音
print("开始录音...")
recorder.start_recording()

# 录音2秒
time.sleep(2)

# 停止录音
print("停止录音...")
recorder.stop_recording()

# 获取录音文件名
audio_file = recorder.get_current_filename()
print(f"录音文件: {audio_file}")

# 获取录音文件路径
audio_path = config.get_recording_path(audio_file)
print(f"录音文件路径: {audio_path}")
print(f"文件是否存在: {audio_path.exists()}")

# 初始化语音识别器
recognizer = SpeechRecognizer(config)

# 转录音频
print("\n开始转录音频...")
transcript = recognizer.transcribe(audio_path)
print(f"转录文本: {transcript}")

# 生成会议纪要
summary_generator = MeetingSummaryGenerator(config)
print("\n开始生成会议纪要...")
summary = summary_generator.generate_summary(transcript)
print("会议纪要生成完成!")

# 保存会议纪要
summary_path = summary_generator.save_summary(summary)
print(f"会议纪要已保存: {summary_path}")

print("\n=== 测试完成 ===")
