import regex as re
from typing import Dict, List

class AuditScanner:
    def __init__(self):
        self.patterns = {
            "email": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
            "phone": re.compile(r"(?<!\d)(?:1[3-9]\d{9}|\d{3,4}-\d{7,8})(?!\d)"),
            "id_card": re.compile(r"\b\d{17}[\dX]\b"),
            "url": re.compile(r"https?://[^\s]+"),
            "ipv4": re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"),
            # Add more from requirements
            "address": re.compile(r"(省|市|区|县|路|街|号)"),
            "isbn": re.compile(r"ISBN[- ]?(?:\d{10}|\d{13})"),
            "social": re.compile(r"(QQ[:：]?\s*\d{5,}|微信|WeChat|微博|@\w+)")
        }

    def scan(self, text: str) -> Dict[str, List[str]]:
        """
        Scan text for sensitive info.
        Returns a dict of rule_name -> list of matches.
        """
        results = {}
        if not text:
            return results

        for name, pattern in self.patterns.items():
            matches = pattern.findall(text)
            if matches:
                # Deduplicate matches
                results[name] = list(set(matches))
        
        return results
