from datetime import datetime
from pathlib import Path
from config_manager import ConfigManager
import re

class MeetingSummaryGenerator:
    def __init__(self, config: ConfigManager):
        self.config = config
    
    def generate_summary(self, transcript: str) -> dict:
        if not transcript or len(transcript) < 10:
            return self._empty_summary()
        print("正在生成会议纪要...")
        summary = self._generate_local_summary(transcript)
        print("会议纪要生成完成!")
        return summary
    
    def _generate_local_summary(self, transcript: str) -> dict:
        sentences = re.split(r'[。！？…\n]+', transcript)
        sentences = [s.strip() for s in sentences if s.strip()]
        overview_sentences = sentences[:2]
        overview = '；'.join(overview_sentences) if overview_sentences else f'会议转录内容共{len(transcript)}字符。'
        decisions = []
        action_items = []
        key_discussions = []
        pending_issues = []
        for s in sentences:
            if any(k in s for k in ["决定", "确认", "同意", "达成"]):
                decisions.append(s)
            elif any(k in s for k in ["需要", "将", "安排", "负责", "计划", "推进"]):
                action_items.append(f"{s} - 待定 - 待定")
            elif any(k in s for k in ["问题", "风险", "困难", "待解决", "阻塞", "挑战"]):
                pending_issues.append(s)
            else:
                key_discussions.append(s)
        key_discussions = key_discussions[:8]
        return {
            'overview': overview,
            'decisions': decisions,
            'action_items': action_items,
            'key_discussions': key_discussions,
            'pending_issues': pending_issues
        }
    
    def _parse_summary(self, summary_text: str) -> dict:
        summary = {
            'overview': '',
            'decisions': [],
            'action_items': [],
            'key_discussions': [],
            'pending_issues': []
        }
        
        current_section = None
        for line in summary_text.split('\n'):
            line = line.strip()
            if not line:
                continue
            
            if line.startswith('## 会议概要'):
                current_section = 'overview'
            elif line.startswith('## 关键决策'):
                current_section = 'decisions'
            elif line.startswith('## 行动项'):
                current_section = 'action_items'
            elif line.startswith('## 重要讨论点'):
                current_section = 'key_discussions'
            elif line.startswith('## 待解决问题'):
                current_section = 'pending_issues'
            elif line.startswith('-'):
                content = line[1:].strip()
                if content and current_section:
                    summary[current_section].append(content)
            elif current_section == 'overview':
                summary['overview'] += line + ' '
        
        summary['overview'] = summary['overview'].strip()
        return summary
    
    def _empty_summary(self) -> dict:
        return {
            'overview': '会议内容过少，无法生成有意义的概要。',
            'decisions': [],
            'action_items': [],
            'key_discussions': [],
            'pending_issues': []
        }
    
    def _fallback_summary(self, transcript: str) -> dict:
        print("使用本地回退模式生成会议纪要...")
        
        sentences = [s.strip() for s in transcript.replace('。', '。\n').replace('！', '！\n').replace('？', '？\n').split('\n') if s.strip()]
        
        return {
            'overview': f'会议转录内容共{len(transcript)}字符，{len(sentences)}句话。由于API调用失败（地区限制），无法生成智能摘要，以下是原始转录文本。',
            'decisions': ['API调用失败，无法提取关键决策'],
            'action_items': ['API调用失败，无法提取行动项'],
            'key_discussions': sentences if sentences else [transcript],
            'pending_issues': ['请配置有效的OpenAI API代理或使用支持的地区']
        }
    
    def save_summary(self, summary: dict, filename: str = None) -> Path:
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"meeting_summary_{timestamp}.txt"
        
        filepath = self.config.get_summary_path(filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("=" * 50 + "\n")
            f.write("会议纪要\n")
            f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 50 + "\n\n")
            
            f.write("## 会议概要\n")
            f.write(summary['overview'] + "\n\n")
            
            if summary['decisions']:
                f.write("## 关键决策\n")
                for decision in summary['decisions']:
                    f.write(f"- {decision}\n")
                f.write("\n")
            
            if summary['action_items']:
                f.write("## 行动项\n")
                for item in summary['action_items']:
                    f.write(f"- {item}\n")
                f.write("\n")
            
            if summary['key_discussions']:
                f.write("## 重要讨论点\n")
                for discussion in summary['key_discussions']:
                    f.write(f"- {discussion}\n")
                f.write("\n")
            
            if summary['pending_issues']:
                f.write("## 待解决问题\n")
                for issue in summary['pending_issues']:
                    f.write(f"- {issue}\n")
                f.write("\n")
        
        print(f"会议纪要已保存: {filepath}")
        return filepath
    
    def generate_and_save(self, transcript: str, filename: str = None) -> Path:
        summary = self.generate_summary(transcript)
        return self.save_summary(summary, filename)
