from PySide6.QtCore import QThread, Signal
from src.convert.stream_converter import StreamConverter

class ConversionWorker(QThread):
    progress = Signal(int, dict) # current, stats
    finished = Signal(dict) # final stats
    error = Signal(str)

    def __init__(self, input_path, output_path, input_fmt, output_fmt, configs):
        super().__init__()
        self.converter = StreamConverter()
        self.input_path = input_path
        self.output_path = output_path
        self.input_fmt = input_fmt
        self.output_fmt = output_fmt
        self.configs = configs

    def run(self):
        try:
            stats = self.converter.convert(
                self.input_path, self.output_path, 
                self.input_fmt, self.output_fmt,
                cleaning_config=self.configs.get('cleaning'),
                quality_config=self.configs.get('quality'),
                audit_config=self.configs.get('audit'),
                progress_callback=self.emit_progress
            )
            self.finished.emit(stats)
        except Exception as e:
            # import traceback
            # traceback.print_exc()
            self.error.emit(str(e))

    def emit_progress(self, current, stats):
        self.progress.emit(current, stats)
