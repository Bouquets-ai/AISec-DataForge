import unicodedata
import regex as re

def normalize_content(text: str) -> str:
    """
    Perform Unicode NFKC normalization and whitespace standardization.
    """
    if not text:
        return ""
    
    # NFKC Normalization (handles variants like ① -> 1)
    text = unicodedata.normalize('NFKC', text)
    
    # Remove Zero Width Characters and BOM
    text = re.sub(r'[\u200B-\u200D\uFEFF\u2060]', '', text)
    
    # Standardize Line Endings to LF
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    
    # Merge consecutive empty lines (more than 2 newlines becomes 2, or just 1?)
    # "合并连续空行" -> usually means reducing multiple blank lines to a single blank line (so \n\n at most)
    # Or if it means "remove empty lines", that's different.
    # Let's assume reducing multiple empty lines to single line break or single empty line.
    # Here we replace 3+ newlines with 2 (paragraph break) or 2+ with 1?
    # "合并连续空行" -> Merge consecutive blank lines.
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    # Strip each line?
    # "去除首尾空白" -> text.strip()
    text = text.strip()
    
    return text
