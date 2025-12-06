# AISec-DataForge

一个功能强大的可视化数据处理工具，专为大语言模型（LLM）微调和预训练数据集设计。支持多格式转换、高级数据清洗、质量控制及敏感信息审计。

[English Documentation](README.md)

## 主要功能

- **多格式支持**：支持 JSON、JSONL 和 Parquet 格式之间的无缝转换。
- **流式处理**：高效处理大规模数据集，内存占用低，支持海量数据转换。
- **高级数据清洗**：
    - Unicode 标准化 (NFKC)。
    - 移除 HTML 标签、URL、Email 及出版元数据（如版权声明、参考书目）。
    - 支持自定义正则清洗规则。
- **质量控制**：
    - **去重**：支持精确去重 (xxHash) 与模糊去重 (MinHash/RapidFuzz)。
    - **过滤**：支持文本长度过滤及低质量内容过滤。
- **格式重塑**：内置 Alpaca 指令格式映射支持，可自动将数据转换为标准的 `instruction`, `input`, `output`, `system` 字段，并支持 4 空格缩进的美化输出。
- **安全审计**：扫描并过滤敏感信息（IP地址、手机号、身份证、密钥等）。
- **友好界面**：基于 PySide6 构建的直观界面，支持实时进度跟踪、日志查看与配置管理。

## 安装说明

1. 克隆仓库：
   ```bash
   git clone https://github.com/yourusername/AISec-DataForge.git
   cd AISec-DataForge
   ```

2. 安装依赖：
   ```bash
   pip install -r requirements.txt
   ```

## 使用指南

1. 启动应用：
   ```bash
   # Windows 用户可以直接运行
   run_gui.bat
   
   # 或使用 Python 运行
   python src/main.py
   ```

2. **功能配置**：
   - **输入/输出**：选择输入文件/文件夹及输出路径。
   - **数据清洗**：启用特定规则（如去除 HTML、规范化空白字符等）。
   - **质量控制**：设置最小/最大文本长度阈值及去重严格程度。
   - **格式映射**：启用“格式重塑”功能，将原始数据一键转换为 LLM 训练所需的 Alpaca 格式。

## 项目结构

- `src/`: 源代码目录
  - `gui/`: PySide6 图形界面逻辑
  - `convert/`: 核心转换与流处理逻辑
  - `cleaning/`: 清洗规则与规范化模块
  - `quality/`: 去重与过滤模块
  - `io/`: 文件读写模块
  - `log_utils/`: 日志配置
- `tests/`: 单元测试
- `samples/`: 示例数据

## 环境要求

- Python 3.10+
- PySide6
- pandas
- pyarrow
- orjson
- rapidfuzz
- loguru

## 许可证

MIT License
