import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.cleaning.rules import RuleCleaner

def test_new_rules():
    cleaner = RuleCleaner()
    
    samples = [
        ("<div>HTML content</div>", "HTML content"),
        ("Check this link: https://example.com/foo", "Check this link: [URL]"),
        ("Contact: user@example.com for info", "Contact: [EMAIL] for info"),
        ("Stop!!!! Please....", "Stop! Please."),
        ("Copyright © 2023 All rights reserved.", ""),
        ("Some text.\nAll rights reserved by Author.", "Some text.")
    ]
    
    # Test all rules enabled
    for input_text, expected in samples:
        # Note: clean() does more than just these rules (e.g. line splitting), but for single lines it should work
        result = cleaner.clean(input_text).strip()
        # For copyright removal, if the whole line is removed, it might return empty string
        if result != expected:
            print(f"FAIL: Input: '{input_text}'")
            print(f"      Expected: '{expected}'")
            print(f"      Got:      '{result}'")
        else:
            print(f"PASS: '{input_text}' -> '{result}'")

if __name__ == "__main__":
    test_new_rules()
