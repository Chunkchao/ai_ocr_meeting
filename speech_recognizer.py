import whisper
import numpy as np
import wave
from pathlib import Path
from config_manager import ConfigManager
import zhconv

class SpeechRecognizer:
    def __init__(self, config: ConfigManager):
        self.config = config
        self.model = None
        self._load_model()
    
    def _load_model(self):
        print(f"正在加载 Whisper 模型: {self.config.whisper_model}...")
        self.model = whisper.load_model(self.config.whisper_model)
        print("Whisper 模型加载完成!")
    
    def transcribe(self, audio_path: str | Path) -> str:
        if isinstance(audio_path, str):
            audio_path = Path(audio_path)
        if not audio_path.exists():
            raise FileNotFoundError(f"音频文件不存在: {audio_path}")
        
        print(f"正在转录音频: {audio_path.name}...")
        
        try:
            # 使用 wave 模块直接加载 WAV 文件
            with wave.open(str(audio_path), 'rb') as wf:
                # 获取音频参数
                n_channels = wf.getnchannels()
                sample_width = wf.getsampwidth()
                frame_rate = wf.getframerate()
                n_frames = wf.getnframes()
                
                # 读取音频数据
                frames = wf.readframes(n_frames)
                
                # 转换为 numpy 数组
                if sample_width == 2:
                    audio_data = np.frombuffer(frames, dtype=np.int16)
                elif sample_width == 4:
                    audio_data = np.frombuffer(frames, dtype=np.int32)
                else:
                    raise ValueError(f"不支持的采样宽度: {sample_width}")
                
                # 如果是立体声，转换为单声道
                if n_channels == 2:
                    audio_data = np.mean(audio_data.reshape(-1, 2), axis=1, dtype=np.int16)
                
                # 转换为 float32
                audio_data = audio_data.astype(np.float32)
                
                # 归一化到 [-1, 1]
                max_val = np.max(np.abs(audio_data))
                if max_val > 0:
                    audio_data /= max_val
                
                # 如果采样率不是 16kHz，进行重采样
                if frame_rate != 16000:
                    print(f"采样率 {frame_rate}Hz 转换为 16000Hz")
                    # 简单的重采样实现
                    import math
                    new_length = int(len(audio_data) * 16000 / frame_rate)
                    indices = np.linspace(0, len(audio_data) - 1, new_length, dtype=np.int32)
                    audio_data = audio_data[indices]
            
            result = self.model.transcribe(
                audio_data,
                language='zh',
                task='transcribe'
            )
        except Exception as e:
            print(f"加载音频失败: {e}")
            raise
        
        text = result['text'].strip()
        # 繁体转简体
        text = zhconv.convert(text, 'zh-cn')
        print(f"转录完成! 文本长度: {len(text)} 字符")
        
        return text
    
    def transcribe_with_timestamps(self, audio_path: str):
        audio_path = Path(audio_path)
        if not audio_path.exists():
            raise FileNotFoundError(f"音频文件不存在: {audio_path}")
        
        print(f"正在转录音频（带时间戳）: {audio_path.name}...")
        
        try:
            # 使用 wave 模块直接加载 WAV 文件
            with wave.open(str(audio_path), 'rb') as wf:
                # 获取音频参数
                n_channels = wf.getnchannels()
                sample_width = wf.getsampwidth()
                frame_rate = wf.getframerate()
                n_frames = wf.getnframes()
                
                # 读取音频数据
                frames = wf.readframes(n_frames)
                
                # 转换为 numpy 数组
                if sample_width == 2:
                    audio_data = np.frombuffer(frames, dtype=np.int16)
                elif sample_width == 4:
                    audio_data = np.frombuffer(frames, dtype=np.int32)
                else:
                    raise ValueError(f"不支持的采样宽度: {sample_width}")
                
                # 如果是立体声，转换为单声道
                if n_channels == 2:
                    audio_data = np.mean(audio_data.reshape(-1, 2), axis=1, dtype=np.int16)
                
                # 转换为 float32
                audio_data = audio_data.astype(np.float32)
                
                # 归一化到 [-1, 1]
                max_val = np.max(np.abs(audio_data))
                if max_val > 0:
                    audio_data /= max_val
                
                # 如果采样率不是 16kHz，进行重采样
                if frame_rate != 16000:
                    print(f"采样率 {frame_rate}Hz 转换为 16000Hz")
                    # 简单的重采样实现
                    import math
                    new_length = int(len(audio_data) * 16000 / frame_rate)
                    indices = np.linspace(0, len(audio_data) - 1, new_length, dtype=np.int32)
                    audio_data = audio_data[indices]
            
            result = self.model.transcribe(
                audio_data,
                language='zh',
                task='transcribe'
            )
        except Exception as e:
            print(f"加载音频失败: {e}")
            raise
        
        segments = []
        for segment in result['segments']:
            segments.append({
                'start': segment['start'],
                'end': segment['end'],
                'text': zhconv.convert(segment['text'].strip(), 'zh-cn')
            })
        
        print(f"转录完成! 共 {len(segments)} 个片段")
        
        return segments
    
    def transcribe_to_file(self, audio_path: str, output_path: str = None):
        text = self.transcribe(audio_path)
        
        if output_path is None:
            audio_path = Path(audio_path)
            output_path = self.config.get_summary_path(
                audio_path.stem + '_transcript.txt'
            )
        else:
            output_path = Path(output_path)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(text)
        
        print(f"转录文本已保存: {output_path}")
        return output_path
