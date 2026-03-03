import sys
from pathlib import Path
from colorama import init, Fore, Style
from config_manager import ConfigManager
from audio_recorder import AudioRecorder
from speech_recognizer import SpeechRecognizer
from meeting_summary_generator import MeetingSummaryGenerator

init(autoreset=True)

class MeetingRecorderApp:
    def __init__(self):
        self.config = ConfigManager()
        self.recorder = AudioRecorder(self.config)
        self.recognizer = SpeechRecognizer(self.config)
        self.summary_generator = MeetingSummaryGenerator(self.config)
        
    def toggle_recording(self):
        if self.recorder.is_recording:
            self.recorder.stop_recording()
            self.process_recording()
        else:
            self.recorder.start_recording()
    
    def process_recording(self):
        audio_file = self.recorder.get_current_filename()
        if not audio_file:
            print("没有找到录音文件")
            return
        
        audio_path = self.config.get_recording_path(audio_file)
        print(f"录音文件路径: {audio_path}")
        print(f"文件是否存在: {audio_path.exists()}")
        
        print("\n" + "=" * 50)
        print("开始处理录音...")
        print("=" * 50)
        
        try:
            transcript = self.recognizer.transcribe(audio_path)
            print(f"\n转录文本预览:\n{transcript[:200]}...\n")
            
            self.summary_generator.generate_and_save(transcript)
            
        except Exception as e:
            print(f"处理录音时出错: {e}")
            import traceback
            traceback.print_exc()
    
    def show_menu(self):
        print("\n" + "=" * 50)
        print("智能会议纪要工具")
        print("=" * 50)
        print("1. 开始录音 (按 Ctrl+R 开始/停止)")
        print("2. 处理现有录音")
        print("3. 查看历史记录")
        print("4. 退出")
        print("=" * 50)
    
    def process_existing_recording(self):
        recordings = self.config.list_recordings()
        
        if not recordings:
            print("没有找到录音文件")
            return
        
        print("\n可用的录音文件:")
        for i, recording in enumerate(recordings, 1):
            print(f"{i}. {recording.name}")
        
        try:
            choice = int(input("\n请选择要处理的录音文件编号: ")) - 1
            if 0 <= choice < len(recordings):
                audio_path = recordings[choice]
                print(f"\n正在处理: {audio_path.name}")
                
                transcript = self.recognizer.transcribe(str(audio_path))
                print(f"\n转录文本预览:\n{transcript[:200]}...\n")
                
                self.summary_generator.generate_and_save(transcript)
            else:
                print("无效的选择")
        except ValueError:
            print("请输入有效的数字")
    
    def show_history(self):
        print("\n" + "=" * 50)
        print("历史记录")
        print("=" * 50)
        
        recordings = self.config.list_recordings()
        summaries = self.config.list_summaries()
        
        print(f"\n录音文件 ({len(recordings)} 个):")
        if recordings:
            for recording in recordings:
                print(f"  - {recording.name}")
        else:
            print("  无")
        
        print(f"\n会议纪要 ({len(summaries)} 个):")
        if summaries:
            for summary in summaries:
                print(f"  - {summary.name}")
        else:
            print("  无")
        
        print("=" * 50)
    
    def run(self):
        print(f"{Fore.GREEN}欢迎使用智能会议纪要工具!{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}快捷键: Ctrl+R (开始/停止录音){Style.RESET_ALL}")
        
        self.recorder.setup_hotkey(self.toggle_recording)
        
        while True:
            self.show_menu()
            choice = input("\n请选择操作 (1-4): ").strip()
            
            if choice == '1':
                if not self.recorder.is_recording:
                    self.recorder.start_recording()
                else:
                    print("录音已在进行中...")
            elif choice == '2':
                self.process_existing_recording()
            elif choice == '3':
                self.show_history()
            elif choice == '4':
                print(f"\n{Fore.GREEN}感谢使用，再见!{Style.RESET_ALL}")
                break
            else:
                print(f"{Fore.RED}无效的选择，请重新输入{Style.RESET_ALL}")

def main():
    try:
        app = MeetingRecorderApp()
        app.run()
    except KeyboardInterrupt:
        print(f"\n\n{Fore.YELLOW}程序已中断{Style.RESET_ALL}")
        sys.exit(0)
    except Exception as e:
        print(f"\n{Fore.RED}程序运行出错: {e}{Style.RESET_ALL}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
