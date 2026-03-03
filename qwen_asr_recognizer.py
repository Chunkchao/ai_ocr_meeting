import torch
import os
from pathlib import Path
from config_manager import ConfigManager
from qwen_asr import Qwen3ASRModel

os.environ['PYTHONIOENCODING'] = 'utf-8'

class QwenASRRecognizer:
    def __init__(self, config: ConfigManager):
        self.config = config
        self.model = None
        self._load_model()
    
    def _load_model(self):
        print("正在加载 Qwen3-ASR-0.6B 模型...")
        device = "cuda:0" if torch.cuda.is_available() else "cpu"
        print(f"使用设备：{device}")
        cache_dir = str(self.config.base_dir / "models" / "qwen_model_cache")
        os.makedirs(cache_dir, exist_ok=True)
        try:
            dtype = torch.bfloat16 if torch.cuda.is_available() else torch.float32
            self.model = Qwen3ASRModel.from_pretrained(
                "Qwen/Qwen3-ASR-0.6B",
                dtype=dtype,
                device_map=device,
            )
            print("Qwen3-ASR-0.6B 模型加载成功！")
        except Exception as e:
            print(f"模型加载失败：{e}")
            raise
    
    def transcribe(self, audio_path: str | Path) -> str:
        if isinstance(audio_path, str):
            audio_path = Path(audio_path)
        if not audio_path.exists():
            raise FileNotFoundError(f"音频文件不存在：{audio_path}")
        print(f"正在转录音频：{audio_path.name}...")
        try:
            results = self.model.transcribe(audio=str(audio_path), language=None)
            text = results[0].text if results and len(results) > 0 else ""
            print(f"转录完成！文本长度：{len(text)} 字符")
            return text
        except Exception as e:
            print(f"转录失败：{e}")
            raise
