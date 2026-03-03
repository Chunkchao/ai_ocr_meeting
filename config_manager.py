import os
from dotenv import load_dotenv
from pathlib import Path

class ConfigManager:
    def __init__(self):
        load_dotenv()
        self.base_dir = Path(__file__).parent
        
    @property
    def openai_api_key(self):
        return os.getenv('OPENAI_API_KEY')
    
    @property
    def whisper_model(self):
        return os.getenv('WHISPER_MODEL', 'base')
    
    @property
    def audio_sample_rate(self):
        return int(os.getenv('AUDIO_SAMPLE_RATE', 16000))
    
    @property
    def audio_channels(self):
        return int(os.getenv('AUDIO_CHANNELS', 1))
    
    @property
    def recordings_dir(self):
        dir_path = self.base_dir / os.getenv('RECORDINGS_DIR', 'recordings')
        dir_path.mkdir(exist_ok=True)
        return dir_path
    
    @property
    def summaries_dir(self):
        dir_path = self.base_dir / os.getenv('SUMMARIES_DIR', 'summaries')
        dir_path.mkdir(exist_ok=True)
        return dir_path
    
    def get_recording_path(self, filename):
        return self.recordings_dir / filename
    
    def get_summary_path(self, filename):
        return self.summaries_dir / filename
    
    def list_recordings(self):
        return sorted(self.recordings_dir.glob('*.wav'))
    
    def list_summaries(self):
        return sorted(self.summaries_dir.glob('*.txt'))
