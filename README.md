# AISec-DataForge

A powerful, GUI-based data processing tool designed for LLM fine-tuning and pre-training datasets. It supports multi-format conversion, advanced data cleaning, quality control, and sensitive information auditing.

[中文文档](README_zh.md)

## Key Features

- **Multi-Format Support**: Seamlessly convert between JSON, JSONL, and Parquet formats.
- **Streaming Processing**: Efficiently handle large datasets with low memory footprint.
- **Advanced Data Cleaning**:
    - Unicode normalization (NFKC).
    - Removal of HTML tags, URLs, emails, and publishing metadata.
    - Custom regex-based cleaning rules.
- **Quality Control**:
    - Exact and Fuzzy deduplication (MinHash/RapidFuzz).
    - Text length filtering.
    - Low-quality content filtering.
- **Format Reshaping**: Built-in support for mapping data to Alpaca instruction format (`instruction`, `input`, `output`, `system`).
- **Security Audit**: Scan and filter sensitive information (IPs, phones, ID cards, keys).
- **User-Friendly GUI**: Intuitive interface built with PySide6, featuring real-time progress tracking and configuration management.

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/AISec-DataForge.git
   cd AISec-DataForge
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Run the application:
   ```bash
   # Windows
   run_gui.bat
   
   # Or using python directly
   python src/main.py
   ```

2. **Configuration**:
   - **I/O**: Select input file/folder and output location.
   - **Cleaning**: Enable specific rules (e.g., remove HTML, normalize whitespace).
   - **Quality**: Set min/max length thresholds and deduplication strictness.
   - **Mapping**: Enable "Format Reshaping" to convert raw data into Alpaca format for LLM training.

## Project Structure

- `src/`: Source code
  - `gui/`: PySide6 user interface
  - `convert/`: Conversion logic and stream processing
  - `cleaning/`: Cleaning rules and normalization
  - `quality/`: Deduplication and filtering
  - `io/`: File readers/writers
  - `log_utils/`: Logging configuration
- `tests/`: Unit tests
- `samples/`: Sample data

## Requirements

- Python 3.10+
- PySide6
- pandas
- pyarrow
- orjson
- rapidfuzz
- loguru

## License

MIT License
