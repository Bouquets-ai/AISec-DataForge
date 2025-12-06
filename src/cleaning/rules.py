import regex as re
from typing import List, Set

class RuleCleaner:
    def __init__(self):
        # Regex patterns for cleaning
        self.patterns = {
            "publishing": re.compile(r"(出版社|出版发行|印刷|责任编辑|版次/印次|开本|印张|字数|定价|印数)"),
            "cip": re.compile(r"(CIP|中国版本图书馆CIP数据核字|TP\d{3,})"),
            "front_matter": re.compile(r"(内容提要|图书在版编目|图灵原创)"),
            "service": re.compile(r"(读者服务热线|反盗版热线|客服/服务热线|邮编)"),
            # Personnel: paragraphs starting with these
            "personnel": re.compile(r"^\s*(致谢|献词|作者/译者简介|编著)", re.MULTILINE),
            # New rules for LLM fine-tuning/pre-training
            "html_tags": re.compile(r"<[^>]+>"),
            "url": re.compile(r"https?://[^\s]+"),
            "email": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
            "copyright": re.compile(r"(Copyright|©|All rights reserved|版权所有)", re.IGNORECASE),
            "excessive_punct": re.compile(r"([!?.。]){4,}")
        }

    def clean(self, text: str, enabled_rules: Set[str] = None) -> str:
        """
        Apply cleaning rules to text.
        """
        if not text:
            return ""

        # Global replacements first (not line-based)
        # These modify the text structure or content significantly
        if enabled_rules is None:
            enabled_rules = set(self.patterns.keys())

        if "html_tags" in enabled_rules:
            text = self.patterns["html_tags"].sub("", text)
        
        if "excessive_punct" in enabled_rules:
            # Replace 4+ puncts with 3 (ellipsis-like) or just 1? Let's go with 1 for cleanliness
            text = self.patterns["excessive_punct"].sub(r"\1", text)
            
        if "url" in enabled_rules:
            text = self.patterns["url"].sub("[URL]", text)
            
        if "email" in enabled_rules:
            text = self.patterns["email"].sub("[EMAIL]", text)

        lines = text.split('\n')
        cleaned_lines = []
        
        # Default enable all if not specified
        if enabled_rules is None:
            enabled_rules = set(self.patterns.keys())

        skip_paragraph = False
        
        for line in lines:
            # Reset skip if it was a single paragraph skip (simple logic)
            # Ideally we detect paragraph boundaries.
            # For now, we treat each line as potential paragraph start if it has newlines.
            
            current_line_skipped = False
            
            # Personnel Rule: Remove paragraphs starting with keywords
            if "personnel" in enabled_rules:
                if self.patterns["personnel"].match(line):
                    # Skip this line
                    current_line_skipped = True
                    # If we were to skip the whole paragraph, we'd need to know where it ends.
                    # For simple text files, paragraphs are often single lines or blocks separated by empty lines.
                    # We'll assume single line or until empty line for simplicity, but here just the matching line.
            
            if not current_line_skipped:
                # Line-based filtering for other keywords
                # If the line contains these keywords, we might want to remove it or clean it.
                # Heuristic: If line is short (< 200 chars) and contains these keywords, remove it (it's likely metadata).
                # If line is long, maybe just remove the match?
                
                for rule_name in ["publishing", "cip", "front_matter", "service", "copyright"]:
                    if rule_name in enabled_rules:
                        pattern = self.patterns[rule_name]
                        if pattern.search(line):
                            if len(line) < 200:
                                current_line_skipped = True
                                break
                            else:
                                # Remove the specific match
                                line = pattern.sub('', line)
            
            if not current_line_skipped:
                cleaned_lines.append(line)
        
        return '\n'.join(cleaned_lines)
