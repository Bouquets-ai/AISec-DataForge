import regex as re

class QualityFilter:
    def __init__(self, min_len: int = 10, max_len: int = -1):
        self.min_len = min_len
        self.max_len = max_len
        # Matches strings that contain only punctuation and whitespace
        self.pure_symbol_pattern = re.compile(r'^[\p{P}\s]+$')

    def is_low_quality(self, text: str) -> bool:
        if not text:
            return True
            
        if len(text) < self.min_len:
            return True
            
        if self.max_len > 0 and len(text) > self.max_len:
            return True
            
        if self.pure_symbol_pattern.match(text):
            return True
            
        return False
