import xxhash
from typing import Set

class ExactDeduplicator:
    def __init__(self):
        self.seen_hashes: Set[int] = set()

    def is_duplicate(self, content: str) -> bool:
        if not content:
            return False
        # Use xxh64 for speed
        h = xxhash.xxh64(content.encode('utf-8')).intdigest()
        if h in self.seen_hashes:
            return True
        self.seen_hashes.add(h)
        return False

    def reset(self):
        self.seen_hashes.clear()
