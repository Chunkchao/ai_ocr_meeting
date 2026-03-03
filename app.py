#!/usr/bin/env python3
"""
Flask 后端应用，提供 API 接口和 WebSocket 通信
"""

import os
import json
import threading
from datetime import datetime
from flask import Flask, render_template, jsonify, request, send_file
from flask_socketio import SocketIO, emit
from config_manager import ConfigManager
from audio_recorder import AudioRecorder
from qwen_asr_recognizer import QwenASRRecognizer
from meeting_summary_generator import MeetingSummaryGenerator

# 初始化 Flask 应用
app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key'
socketio = SocketIO(app, cors_allowed_origins="*")

# 全局变量
config = ConfigManager()
recorder = AudioRecorder(config)
recognizer = QwenASRRecognizer(config)
summary_generator = MeetingSummaryGenerator(config)

is_recording = False
recording_thread = None
recording_start_time = None

# 路由
@app.route('/')
def index():
    """首页"""
    return render_template('index.html')

@app.route('/api/start-recording', methods=['POST'])
def start_recording():
    """开始录音"""
    global is_recording, recording_thread, recording_start_time
    
    if not is_recording:
        try:
            # 立即设置状态为录音中
            is_recording = True
            recording_start_time = datetime.now()
            
            # 启动录音线程
            def recording_task():
                while is_recording:
                    socketio.sleep(1)
                    if is_recording:
                        elapsed_time = datetime.now() - recording_start_time
                        minutes, seconds = divmod(int(elapsed_time.total_seconds()), 60)
                        time_str = f"{minutes:02d}:{seconds:02d}"
                        socketio.emit('recording_time', {'time': time_str})
            
            # 启动录音线程
            socketio.start_background_task(recording_task)
            
            # 启动录音
            def start_recording_task():
                try:
                    recorder.start_recording()
                    socketio.emit('recording_status', {'status': 'recording', 'file': recorder.get_current_filename()})
                except Exception as e:
                    global is_recording
                    is_recording = False
                    socketio.emit('recording_status', {'status': 'stopped', 'file': ''})
                    print(f"录音启动失败: {e}")
            
            # 异步启动录音
            socketio.start_background_task(start_recording_task)
            
            # 立即返回成功响应
            return jsonify({'status': 'success', 'message': '开始录音'})
        except Exception as e:
            is_recording = False
            return jsonify({'status': 'error', 'message': str(e)})
    else:
        return jsonify({'status': 'error', 'message': '录音已在进行中'})

@app.route('/api/stop-recording', methods=['POST'])
def stop_recording():
    """停止录音"""
    global is_recording, recording_thread
    
    if is_recording:
        try:
            # 立即设置状态为停止录音
            is_recording = False
            audio_file = recorder.get_current_filename()
            
            # 停止录音并处理 - 使用线程避免阻塞
            def stop_recording_task():
                try:
                    # 在后台线程中停止录音
                    recorder.stop_recording()
                    
                    # 处理录音
                    socketio.emit('processing_status', {'status': 'start'})
                    
                    # 转录音频
                    audio_path = config.get_recording_path(audio_file)
                    transcript = recognizer.transcribe(audio_path)
                    
                    # 生成会议纪要
                    summary = summary_generator.generate_summary(transcript)
                    summary_path = summary_generator.save_summary(summary)
                    
                    # 读取纪要内容
                    with open(summary_path, 'r', encoding='utf-8') as f:
                        summary_content = f.read()
                    
                    socketio.emit('processing_status', {'status': 'complete'})
                    socketio.emit('summary_generated', {
                        'content': summary_content,
                        'file': audio_file,
                        'summary_file': summary_path.name
                    })
                    socketio.emit('recording_status', {'status': 'stopped', 'file': audio_file})
                except Exception as e:
                    socketio.emit('processing_status', {'status': 'error', 'message': str(e)})
                    socketio.emit('recording_status', {'status': 'stopped', 'file': audio_file})
            
            # 使用普通线程异步执行，避免阻塞主线程
            import threading
            thread = threading.Thread(target=stop_recording_task)
            thread.daemon = True
            thread.start()
            
            # 立即返回成功响应
            return jsonify({'status': 'success', 'message': '停止录音'})
        except Exception as e:
            return jsonify({'status': 'error', 'message': str(e)})
    else:
        return jsonify({'status': 'error', 'message': '当前没有在录音'})

@app.route('/api/recordings', methods=['GET'])
def get_recordings():
    """获取录音文件列表"""
    recordings = config.list_recordings()
    recording_list = [{
        'name': r.name,
        'path': str(r),
        'size': r.stat().st_size,
        'mtime': r.stat().st_mtime
    } for r in recordings]
    return jsonify(recording_list)

@app.route('/api/summaries', methods=['GET'])
def get_summaries():
    """获取纪要文件列表"""
    summaries = config.list_summaries()
    summary_list = [{
        'name': s.name,
        'path': str(s),
        'size': s.stat().st_size,
        'mtime': s.stat().st_mtime
    } for s in summaries]
    return jsonify(summary_list)

@app.route('/api/summary/<filename>', methods=['GET'])
def get_summary(filename):
    """获取纪要内容"""
    summary_path = config.get_summary_path(filename)
    if summary_path.exists():
        with open(summary_path, 'r', encoding='utf-8') as f:
            content = f.read()
        return jsonify({'content': content})
    else:
        return jsonify({'status': 'error', 'message': '文件不存在'})

@app.route('/api/process-audio', methods=['POST'])
def process_audio():
    """处理音频文件"""
    filename = request.json.get('filename')
    if not filename:
        return jsonify({'status': 'error', 'message': '缺少文件名'})
    
    try:
        # 处理录音
        def process_recording():
            try:
                socketio.emit('processing_status', {'status': 'start'})
                
                # 转录音频
                audio_path = config.get_recording_path(filename)
                transcript = recognizer.transcribe(audio_path)
                
                # 生成会议纪要
                summary = summary_generator.generate_summary(transcript)
                summary_path = summary_generator.save_summary(summary)
                
                # 读取纪要内容
                with open(summary_path, 'r', encoding='utf-8') as f:
                    summary_content = f.read()
                
                socketio.emit('processing_status', {'status': 'complete'})
                socketio.emit('summary_generated', {
                    'content': summary_content,
                    'file': filename,
                    'summary_file': summary_path.name
                })
            except Exception as e:
                socketio.emit('processing_status', {'status': 'error', 'message': str(e)})
        
        # 启动处理线程
        socketio.start_background_task(process_recording)
        
        return jsonify({'status': 'success', 'message': '开始处理音频'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

# WebSocket事件
@socketio.on('connect')
def handle_connect():
    """客户端连接"""
    print('客户端已连接')
    emit('connected', {'message': '连接成功'})

@socketio.on('disconnect')
def handle_disconnect():
    """客户端断开连接"""
    print('客户端已断开连接')

# 启动应用
if __name__ == '__main__':
    # 创建templates目录
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)
