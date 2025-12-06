import sys
import os
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                               QLabel, QPushButton, QProgressBar, QTextEdit, 
                               QFileDialog, QComboBox, QLineEdit, QGroupBox, QFormLayout)
from PySide6.QtCore import Qt
from src.gui.views.config_panel import ConfigPanel
from src.gui.worker import ConversionWorker

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AISec DataForge - 多格式数据转换与清洗工具")
        self.resize(900, 700)
        
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)
        
        # File Selection Area
        self.setup_file_selection()
        
        # Config Area
        self.config_panel = ConfigPanel()
        self.layout.addWidget(self.config_panel)
        
        # Progress Area
        self.setup_progress_area()
        
        # Log Area
        self.log_area = QTextEdit()
        self.log_area.setReadOnly(True)
        self.layout.addWidget(self.log_area)
        
        self.worker = None

    def setup_file_selection(self):
        group = QGroupBox("文件选择 (支持将文件拖入窗口)")
        layout = QFormLayout()
        
        # Input
        in_layout = QHBoxLayout()
        self.input_path = QLineEdit()
        self.input_path.setPlaceholderText("拖拽文件到此处或点击浏览...")
        
        btn_browse_in = QPushButton("浏览")
        btn_browse_in.clicked.connect(self.browse_input)
        
        self.input_fmt = QComboBox()
        self.input_fmt.addItems(["json", "jsonl", "parquet"])
        
        in_layout.addWidget(self.input_path)
        in_layout.addWidget(btn_browse_in)
        in_layout.addWidget(self.input_fmt)
        
        layout.addRow("输入文件:", in_layout)
        
        # Output
        out_layout = QHBoxLayout()
        self.output_path = QLineEdit()
        btn_browse_out = QPushButton("浏览")
        btn_browse_out.clicked.connect(self.browse_output)
        
        self.output_fmt = QComboBox()
        self.output_fmt.addItems(["jsonl", "json", "parquet"])
        
        out_layout.addWidget(self.output_path)
        out_layout.addWidget(btn_browse_out)
        out_layout.addWidget(self.output_fmt)
        
        layout.addRow("输出文件:", out_layout)
        
        group.setLayout(layout)
        self.layout.addWidget(group)
        
        # Enable Drag & Drop on the window
        self.setAcceptDrops(True)

    def setup_progress_area(self):
        layout = QHBoxLayout()
        self.start_btn = QPushButton("开始转换")
        self.start_btn.clicked.connect(self.start_conversion)
        self.start_btn.setMinimumHeight(40)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        
        layout.addWidget(self.start_btn)
        layout.addWidget(self.progress_bar)
        
        self.layout.addLayout(layout)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.accept()
        else:
            event.ignore()

    def dropEvent(self, event):
        files = [u.toLocalFile() for u in event.mimeData().urls()]
        if files:
            self.input_path.setText(files[0])
            # Auto detect format
            ext = os.path.splitext(files[0])[1].lower()
            if ext == '.json':
                self.input_fmt.setCurrentText('json')
            elif ext == '.jsonl':
                self.input_fmt.setCurrentText('jsonl')
            elif ext == '.parquet':
                self.input_fmt.setCurrentText('parquet')

    def browse_input(self):
        f, _ = QFileDialog.getOpenFileName(self, "选择输入文件")
        if f:
            self.input_path.setText(f)
            ext = os.path.splitext(f)[1].lower()
            if ext == '.json': self.input_fmt.setCurrentText('json')
            elif ext == '.jsonl': self.input_fmt.setCurrentText('jsonl')
            elif ext == '.parquet': self.input_fmt.setCurrentText('parquet')

    def browse_output(self):
        f, _ = QFileDialog.getSaveFileName(self, "保存输出文件")
        if f:
            self.output_path.setText(f)

    def log(self, msg):
        self.log_area.append(msg)

    def start_conversion(self):
        input_file = self.input_path.text()
        output_file = self.output_path.text()
        
        if not input_file or not output_file:
            self.log("错误: 请指定输入和输出文件")
            return
            
        configs = self.config_panel.get_configs()
        
        self.start_btn.setEnabled(False)
        self.progress_bar.setValue(0)
        self.progress_bar.setRange(0, 0) # Indeterminate mode
        self.log(f"开始转换: {input_file} -> {output_file}")
        
        self.worker = ConversionWorker(
            input_file, output_file, 
            self.input_fmt.currentText(), 
            self.output_fmt.currentText(),
            configs
        )
        self.worker.progress.connect(self.on_progress)
        self.worker.finished.connect(self.on_finished)
        self.worker.error.connect(self.on_error)
        self.worker.start()

    def on_progress(self, current, stats):
        self.progress_bar.setFormat(f"已处理: {current}")

    def on_finished(self, stats):
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(100)
        self.progress_bar.setFormat("完成")
        self.start_btn.setEnabled(True)
        self.log("转换完成!")
        
        # Format stats for display
        report = [
            f"总处理: {stats['total']}",
            f"成功输出: {stats['processed']}",
            f"质量过滤丢弃: {stats['dropped_quality']}",
            f"重复丢弃: {stats['dropped_dedup']}",
            f"错误: {stats['errors']}",
            "敏感信息命中:"
        ]
        for k, v in stats['audit_matches'].items():
            report.append(f"  - {k}: {v}")
            
        self.log("\n".join(report))

    def on_error(self, msg):
        self.start_btn.setEnabled(True)
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setFormat("出错")
        self.log(f"错误: {msg}")
