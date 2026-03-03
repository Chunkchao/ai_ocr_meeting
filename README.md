# 智能会议纪要工具

一个基于本地语音识别与摘要生成的会议记录工具，支持网页端实时录音、语音转写、结构化纪要生成与历史管理。

## 项目概述

- 语音识别：集成 Qwen3-ASR-0.6B 本地推理，支持中文与多语言语音转文字
- 纪要生成：采用本地规则抽取会议概要、关键决策、行动项、重要讨论点、待解决问题
- 网页前端：Flask + Socket.IO 提供控制、进度条与预览，处理进度可视化
- 文件管理：录音与纪要统一管理，支持历史查看与二次处理

## 项目结构

```
ai_ocr_meeting/
├── requirements.txt              # 项目依赖
├── config_manager.py             # 配置管理
├── audio_recorder.py             # 音频录制
├── qwen_asr_recognizer.py        # Qwen3-ASR 推理
├── meeting_summary_generator.py  # 本地摘要生成与保存
├── app.py                        # Web 应用入口（Flask + Socket.IO）
├── templates/index.html          # 前端页面
└── static/                       # 前端样式与脚本
```

## 安装与运行

### 1. 创建虚拟环境（推荐）

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

首次运行会自动下载 Qwen3-ASR-0.6B 模型权重（约 1.9GB），请确保网络与磁盘空间充足。

### 3. 启动 Web 应用

```bash
python app.py
```

浏览器访问：`http://localhost:5000`

### 使用说明

- 开始录音/停止录音：在页面点击按钮控制，完成后自动转写并生成纪要
- 处理音频文件：从录音文件列表选择，后台转写与生成纪要，进度条显示过程
- 查看历史纪要：按时间排序展示，支持预览与下载

## 配置与输出

- 录音文件：保存在 `recordings/`，命名格式 `recording_YYYYMMDD_HHMMSS.wav`
- 会议纪要：保存在 `summaries/`，包含以下结构：
  - 会议概要
  - 关键决策
  - 行动项（自动补充负责人/截止日期为“待定”）
  - 重要讨论点
  - 待解决问题

## 系统要求

- Python 3.8+
- Windows/Linux/MacOS
- 麦克风设备（录音）
- CPU 可运行，建议配备 GPU 以提升识别速度

## 常见问题

### PyAudio 安装失败（Windows）

```bash
pip install pipwin
pipwin install pyaudio
```

### 模型下载缓慢

首次加载会自动拉取模型权重，请耐心等待。后续运行使用本地缓存。

## 项目现状总结

- 已完成
  - Qwen3-ASR-0.6B 本地推理接入
  - 网页端实时录音与进度条优化（渐进填充至 95%，完成后 100%）
  - 本地摘要生成，取消外部 API 调用
  - 历史录音与纪要管理
- 待持续优化
  - 大文件转写的性能与稳定性
  - 行动项负责人与日期的智能抽取（正则/规则增强）

## 未来规划

- 知识图谱记忆（MCP）
  - 引入 Knowledge Graph Memory MCP 管理会议知识：Meeting、Participant、AgendaItem、Decision、ActionItem、Location、Time
  - 模板渲染时读取图谱上下文，支持可自定义模板（Markdown/Docx）
- Windows 元数据采集
  - 读取本机会议软件（如腾讯会议/飞书/钉钉）窗口标题与控件，解析会议主题、参会人员
  - 集成 Outlook/Exchange 日历，通过时间段匹配补充地点与参会信息
  - 保持本地处理与隐私安全，提供开关与可见日志
- 转写增强
  - 支持 VAD 分段与长音频并行处理
  - 引入 Forced Aligner 提供时间戳与更精细的对齐信息
- 前端体验
  - 模板管理页与预览
  - 图谱检索与筛选（按主题/参会人/时间）

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！
