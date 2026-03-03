import numpy as np
import wave
from pathlib import Path
from config_manager import ConfigManager
import os

class FunASRRecognizer:
    def __init__(self, config: ConfigManager):
        self.config = config
        self.model = None
        self._load_model()
    
    def _load_model(self):
        print("正在加载 FunASR 模型...")
        from funasr import AutoModel
        
        # 设置模型缓存目录到项目目录
        model_dir = self.config.base_dir / "models"
        model_dir.mkdir(exist_ok=True)
        os.environ["MODELSCOPE_CACHE"] = str(model_dir)
        
        # 使用较小的模型
        self.model = AutoModel(
            model="paraformer-zh",
            vad_model="fsmn-vad",
            punc_model="ct-punc",
            model_hub="ms_local",
            disable_update=True,
            disable_log=True,
        )
        print("FunASR 模型加载完成!")
    
    def transcribe(self, audio_path: str | Path) -> str:
        if isinstance(audio_path, str):
            audio_path = Path(audio_path)
        if not audio_path.exists():
            raise FileNotFoundError(f"音频文件不存在: {audio_path}")
        
        print(f"正在转录音频: {audio_path.name}...")
        
        result = self.model.generate(input=str(audio_path))
        
        if result and len(result) > 0:
            text = result[0].get("text", "")
        else:
            text = ""
        
        print(f"转录完成! 文本长度: {len(text)} 字符")
        
        return text
