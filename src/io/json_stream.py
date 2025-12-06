import ijson
import orjson
from typing import Generator, Any
import os

def read_json_stream(file_path: str) -> Generator[Any, None, None]:
    """
    Stream read a JSON file. 
    Assumes the JSON is a list of objects.
    """
    with open(file_path, 'rb') as f:
        # ijson.items(f, 'item') parses a JSON array and yields elements
        # If the root is not an array, this might need adjustment (e.g., 'item' for root object?)
        # Usually datasets are list of dicts.
        try:
            yield from ijson.items(f, 'item')
        except Exception as e:
            # If it fails, maybe it's not a standard list. 
            # But for this tool, we assume standard list format for bulk conversion.
            raise ValueError(f"Failed to parse JSON stream: {e}")

def read_jsonl_stream(file_path: str) -> Generator[Any, None, None]:
    with open(file_path, 'rb') as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    yield orjson.loads(line)
                except orjson.JSONDecodeError:
                    continue

def write_jsonl(data: Generator[Any, None, None], output_path: str):
    with open(output_path, 'wb') as f:
        for item in data:
            f.write(orjson.dumps(item, option=orjson.OPT_APPEND_NEWLINE))

def write_json(data: Generator[Any, None, None], output_path: str):
    # Writing a large JSON list from a generator is tricky to do efficiently without memory overhead
    # We manually construct the list structure
    with open(output_path, 'wb') as f:
        f.write(b'[')
        first = True
        for item in data:
            if not first:
                f.write(b',')
            f.write(orjson.dumps(item))
            first = False
        f.write(b']')
