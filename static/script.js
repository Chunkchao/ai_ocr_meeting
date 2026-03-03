// 全局变量
let socket;
let isRecording = false;
let isDarkTheme = false;
let elements = {};
let processingInterval = null;
let processingProgress = 0;

// 初始化
function init() {
    // 获取DOM元素
    elements = {
        startRecording: document.getElementById('start-recording'),
        processAudio: document.getElementById('process-audio'),
        viewHistory: document.getElementById('view-history'),
        viewRecordings: document.getElementById('view-recordings'),
        toggleTheme: document.getElementById('toggle-theme'),
        exit: document.getElementById('exit'),
        recordingTime: document.getElementById('recording-time'),
        recordingStatus: document.getElementById('recording-status'),
        progressFill: document.getElementById('progress-fill'),
        progressText: document.getElementById('progress-text'),
        tabPreview: document.getElementById('tab-preview'),
        tabHistory: document.getElementById('tab-history'),
        previewContent: document.getElementById('preview-content'),
        historyContent: document.getElementById('history-content'),
        audioModal: document.getElementById('audio-modal'),
        closeModal: document.getElementById('close-modal'),
        audioList: document.getElementById('audio-list')
    };
    
    // 初始化WebSocket连接
    initWebSocket();
    
    // 初始化事件监听器
    initEventListeners();
    
    // 加载历史纪要
    loadHistory();
    
    // 加载录音文件
    loadRecordings();
    
    // 检查主题设置
    checkTheme();
}

// 初始化WebSocket连接
function initWebSocket() {
    socket = io();
    
    socket.on('connect', function() {
        console.log('WebSocket连接成功');
    });
    
    socket.on('recording_time', function(data) {
        elements.recordingTime.textContent = data.time;
    });
    
    socket.on('recording_status', function(data) {
        updateRecordingStatus(data.status, data.file);
    });
    
    socket.on('processing_status', function(data) {
        updateProcessingStatus(data.status, data.message);
    });
    
    socket.on('summary_generated', function(data) {
        updateSummary(data.content);
    });
    
    socket.on('disconnect', function() {
        console.log('WebSocket连接断开');
    });
}

// 初始化事件监听器
function initEventListeners() {
    // 开始录音按钮
    elements.startRecording.addEventListener('click', function() {
        if (isRecording) {
            stopRecording();
        } else {
            startRecording();
        }
    });
    
    // 处理音频按钮
    elements.processAudio.addEventListener('click', function() {
        openAudioModal();
    });
    
    // 查看历史纪要按钮
    elements.viewHistory.addEventListener('click', function() {
        switchTab('history');
    });
    
    // 查看录音文件按钮
    elements.viewRecordings.addEventListener('click', function() {
        openAudioModal();
    });
    
    // 切换主题按钮
    elements.toggleTheme.addEventListener('click', function() {
        toggleTheme();
    });
    
    // 退出按钮
    elements.exit.addEventListener('click', function() {
        if (confirm('确定要退出程序吗？')) {
            window.close();
        }
    });
    
    // 标签页切换
    elements.tabPreview.addEventListener('click', function() {
        switchTab('preview');
    });
    
    elements.tabHistory.addEventListener('click', function() {
        switchTab('history');
    });
    
    // 关闭模态框
    elements.closeModal.addEventListener('click', function() {
        closeModal();
    });
    
    // 点击模态框外部关闭
    elements.audioModal.addEventListener('click', function(e) {
        if (e.target === elements.audioModal) {
            closeModal();
        }
    });
    
    // 快捷键
    document.addEventListener('keydown', function(e) {
        if (e.ctrlKey && e.key === 'r') {
            e.preventDefault();
            if (isRecording) {
                stopRecording();
            } else {
                startRecording();
            }
        }
        if (e.ctrlKey && e.key === 'q') {
            e.preventDefault();
            if (confirm('确定要退出程序吗？')) {
                window.close();
            }
        }
    });
}

// 开始录音
function startRecording() {
    fetch('/api/start-recording', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {
            isRecording = true;
            // 保留事件监听器，只更新文本
            const textNode = Array.from(elements.startRecording.childNodes).find(node => node.nodeType === Node.TEXT_NODE);
            if (textNode) {
                textNode.textContent = '停止录音';
            }
            elements.startRecording.classList.remove('primary-btn');
            elements.startRecording.classList.add('danger-btn');
            elements.startRecording.querySelector('.btn-icon').textContent = '⏹️';
            elements.recordingStatus.textContent = '录音中...';
            elements.recordingStatus.classList.add('recording');
        } else {
            alert(data.message);
        }
    })
    .catch(error => {
        console.error('错误:', error);
        alert('操作失败，请重试');
    });
}

// 停止录音
function stopRecording() {
    fetch('/api/stop-recording', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {
            isRecording = false;
            // 保留事件监听器，只更新文本
            const textNode = Array.from(elements.startRecording.childNodes).find(node => node.nodeType === Node.TEXT_NODE);
            if (textNode) {
                textNode.textContent = '开始录音';
            }
            elements.startRecording.classList.remove('danger-btn');
            elements.startRecording.classList.add('primary-btn');
            elements.startRecording.querySelector('.btn-icon').textContent = '🎙️';
            elements.recordingStatus.textContent = '就绪';
            elements.recordingStatus.classList.remove('recording');
        } else {
            alert(data.message);
        }
    })
    .catch(error => {
        console.error('错误:', error);
        alert('操作失败，请重试');
    });
}

// 更新录音状态
function updateRecordingStatus(status, file) {
    if (status === 'recording') {
        isRecording = true;
        // 保留事件监听器，只更新文本
        const textNode = Array.from(elements.startRecording.childNodes).find(node => node.nodeType === Node.TEXT_NODE);
        if (textNode) {
            textNode.textContent = '停止录音';
        }
        elements.startRecording.classList.remove('primary-btn');
        elements.startRecording.classList.add('danger-btn');
        elements.startRecording.querySelector('.btn-icon').textContent = '⏹️';
        elements.recordingStatus.textContent = '录音中...';
        elements.recordingStatus.classList.add('recording');
    } else if (status === 'stopped') {
        isRecording = false;
        // 保留事件监听器，只更新文本
        const textNode = Array.from(elements.startRecording.childNodes).find(node => node.nodeType === Node.TEXT_NODE);
        if (textNode) {
            textNode.textContent = '开始录音';
        }
        elements.startRecording.classList.remove('danger-btn');
        elements.startRecording.classList.add('primary-btn');
        elements.startRecording.querySelector('.btn-icon').textContent = '🎙️';
        elements.recordingStatus.textContent = '就绪';
        elements.recordingStatus.classList.remove('recording');
    }
}

// 更新处理状态
function updateProcessingStatus(status, message) {
    if (status === 'start') {
        // 初始化进度条并启动模拟进度
        processingProgress = 0;
        elements.progressFill.style.width = '0%';
        elements.progressText.textContent = '语音转写中...';
        
        // 清理已有定时器
        if (processingInterval) {
            clearInterval(processingInterval);
        }
        // 模拟进度：逐步填充到95%，等待后端完成事件
        processingInterval = setInterval(() => {
            if (processingProgress < 95) {
                processingProgress += 1; // 每次增加1%
                elements.progressFill.style.width = processingProgress + '%';
            } else {
                clearInterval(processingInterval);
                processingInterval = null;
            }
        }, 200);
    } else if (status === 'complete') {
        // 完成：填充到100%，并清理定时器
        if (processingInterval) {
            clearInterval(processingInterval);
            processingInterval = null;
        }
        elements.progressFill.style.width = '100%';
        elements.progressText.textContent = '处理完成';
        
        // 3秒后重置进度条
        setTimeout(() => {
            elements.progressFill.style.width = '0%';
            elements.progressText.textContent = '就绪';
        }, 3000);
    } else if (status === 'error') {
        // 出错：清理定时器并重置
        if (processingInterval) {
            clearInterval(processingInterval);
            processingInterval = null;
        }
        elements.progressFill.style.width = '0%';
        elements.progressText.textContent = `错误: ${message}`;
    }
}

// 更新纪要内容
function updateSummary(content) {
    elements.previewContent.innerHTML = `
        <div class="summary-text">${content}</div>
    `;
    switchTab('preview');
}

// 切换标签页
function switchTab(tab) {
    if (tab === 'preview') {
        elements.tabPreview.classList.add('active');
        elements.tabHistory.classList.remove('active');
        elements.previewContent.classList.add('active');
        elements.historyContent.classList.remove('active');
    } else if (tab === 'history') {
        elements.tabHistory.classList.add('active');
        elements.tabPreview.classList.remove('active');
        elements.historyContent.classList.add('active');
        elements.previewContent.classList.remove('active');
        loadHistory();
    }
}

// 打开音频选择模态框
function openAudioModal() {
    loadRecordings();
    elements.audioModal.classList.add('show');
}

// 关闭模态框
function closeModal() {
    elements.audioModal.classList.remove('show');
}

// 加载录音文件
function loadRecordings() {
    fetch('/api/recordings')
    .then(response => response.json())
    .then(data => {
        elements.audioList.innerHTML = '';
        
        if (data.length === 0) {
            elements.audioList.innerHTML = '<div class="empty-state"><div class="empty-icon">🎤</div><p>暂无录音文件</p></div>';
            return;
        }
        
        data.forEach(audio => {
            const item = document.createElement('div');
            item.className = 'file-item';
            item.innerHTML = `
                <div class="file-info">
                    <div class="file-name">${audio.name}</div>
                    <div class="file-meta">${formatDate(audio.mtime)}</div>
                </div>
                <div class="file-size">${formatSize(audio.size)}</div>
            `;
            
            item.addEventListener('click', function() {
                processAudioFile(audio.name);
                closeModal();
            });
            
            elements.audioList.appendChild(item);
        });
    })
    .catch(error => {
        console.error('错误:', error);
        elements.audioList.innerHTML = '<div class="empty-state"><div class="empty-icon">❌</div><p>加载失败</p></div>';
    });
}

// 处理音频文件
function processAudioFile(filename) {
    fetch('/api/process-audio', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ filename: filename })
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {
            alert('开始处理音频文件');
        } else {
            alert(data.message);
        }
    })
    .catch(error => {
        console.error('错误:', error);
        alert('操作失败，请重试');
    });
}

// 加载历史纪要
function loadHistory() {
    fetch('/api/summaries')
    .then(response => response.json())
    .then(data => {
        const historyList = elements.historyContent.querySelector('.history-list');
        historyList.innerHTML = '';
        
        if (data.length === 0) {
            historyList.innerHTML = '<div class="empty-state"><div class="empty-icon">📋</div><p>暂无历史纪要</p></div>';
            return;
        }
        
        data.forEach(summary => {
            const item = document.createElement('div');
            item.className = 'history-item';
            item.innerHTML = `
                <h4>${summary.name}</h4>
                <p>${formatDate(summary.mtime)}</p>
                <div class="summary-preview">加载中...</div>
            `;
            
            // 加载纪要内容
            fetch(`/api/summary/${summary.name}`)
            .then(response => response.json())
            .then(data => {
                if (data.content) {
                    const preview = item.querySelector('.summary-preview');
                    preview.textContent = data.content.substring(0, 100) + '...';
                }
            });
            
            item.addEventListener('click', function() {
                fetch(`/api/summary/${summary.name}`)
                .then(response => response.json())
                .then(data => {
                    if (data.content) {
                        updateSummary(data.content);
                    }
                });
            });
            
            historyList.appendChild(item);
        });
    })
    .catch(error => {
        console.error('错误:', error);
        const historyList = elements.historyContent.querySelector('.history-list');
        historyList.innerHTML = '<div class="empty-state"><div class="empty-icon">❌</div><p>加载失败</p></div>';
    });
}

// 切换主题
function toggleTheme() {
    isDarkTheme = !isDarkTheme;
    document.body.classList.toggle('dark-theme', isDarkTheme);
    
    // 保存主题设置
    localStorage.setItem('darkTheme', isDarkTheme);
    
    // 更新按钮文本
    if (isDarkTheme) {
        elements.toggleTheme.querySelector('.btn-icon').textContent = '☀️';
        // 保留图标，只更新文本
        const textNode = Array.from(elements.toggleTheme.childNodes).find(node => node.nodeType === Node.TEXT_NODE);
        if (textNode) {
            textNode.textContent = ' 切换亮色主题';
        }
    } else {
        elements.toggleTheme.querySelector('.btn-icon').textContent = '🌙';
        // 保留图标，只更新文本
        const textNode = Array.from(elements.toggleTheme.childNodes).find(node => node.nodeType === Node.TEXT_NODE);
        if (textNode) {
            textNode.textContent = ' 切换暗色主题';
        }
    }
}

// 检查主题设置
function checkTheme() {
    const savedTheme = localStorage.getItem('darkTheme');
    if (savedTheme === 'true') {
        isDarkTheme = true;
        document.body.classList.add('dark-theme');
        elements.toggleTheme.querySelector('.btn-icon').textContent = '☀️';
        // 保留图标，只更新文本
        const textNode = Array.from(elements.toggleTheme.childNodes).find(node => node.nodeType === Node.TEXT_NODE);
        if (textNode) {
            textNode.textContent = ' 切换亮色主题';
        }
    }
}

// 格式化日期
function formatDate(timestamp) {
    const date = new Date(timestamp * 1000);
    return date.toLocaleString('zh-CN');
}

// 格式化文件大小
function formatSize(bytes) {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

// 页面加载完成后初始化
window.addEventListener('DOMContentLoaded', init);
