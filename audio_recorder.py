import pyaudio
import wave
import threading
import keyboard
from datetime import datetime
from pathlib import Path
from config_manager import ConfigManager

class AudioRecorder:
    def __init__(self, config: ConfigManager):
        self.config = config
        self.is_recording = False
        self.frames = []
        self.audio = None
        self.stream = None
        self.current_filename = None
        self._lock = threading.Lock()
        
    def _callback(self, in_data, frame_count, time_info, status):
        """PyAudio回调函数"""
        with self._lock:
            if self.is_recording:
                self.frames.append(in_data)
                return (in_data, pyaudio.paContinue)
            else:
                return (in_data, pyaudio.paComplete)
        
    def start_recording(self):
        if self.is_recording:
            print("录音已在进行中...")
            return
        
        self.is_recording = True
        self.frames = []
        self.current_filename = self._generate_filename()
        
        self.audio = pyaudio.PyAudio()
        self.stream = self.audio.open(
            format=pyaudio.paInt16,
            channels=self.config.audio_channels,
            rate=self.config.audio_sample_rate,
            input=True,
            frames_per_buffer=1024,
            stream_callback=self._callback
        )
        
        print(f"\n开始录音... (按 Ctrl+R 停止录音)")
        print(f"录音文件: {self.current_filename}")
        
        self.stream.start_stream()
        
    def stop_recording(self):
        if not self.is_recording:
            print("当前没有在录音...")
            return
        
        with self._lock:
            self.is_recording = False
        
        # 停止流
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
        
        if self.audio:
            self.audio.terminate()
        
        self._save_recording()
        print(f"录音已保存: {self.current_filename}")
    
    def _save_recording(self):
        if not self.frames:
            return
        
        filepath = self.config.get_recording_path(self.current_filename)
        
        with wave.open(str(filepath), 'wb') as wf:
            wf.setnchannels(self.config.audio_channels)
            wf.setsampwidth(self.audio.get_sample_size(pyaudio.paInt16))
            wf.setframerate(self.config.audio_sample_rate)
            wf.writeframes(b''.join(self.frames))
    
    def _generate_filename(self):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"recording_{timestamp}.wav"
    
    def setup_hotkey(self, callback):
        keyboard.add_hotkey('ctrl+r', callback)
        print("快捷键已设置: Ctrl+R (开始/停止录音)")
    
    def get_current_filename(self):
        return self.current_filename
