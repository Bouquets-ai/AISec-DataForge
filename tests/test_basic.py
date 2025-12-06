import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.convert.stream_converter import StreamConverter

def test_conversion():
    converter = StreamConverter()
    input_path = "samples/test.json"
    output_path = "samples/test_out.jsonl"
    
    config = {
        "enabled": True,
        "text_fields": ["text"],
        "rules": ["publishing"]
    }
    
    audit_config = {"enabled": True}
    quality_config = {"enabled": True}
    
    try:
        stats = converter.convert(
            input_path, output_path, "json", "jsonl",
            cleaning_config=config,
            audit_config=audit_config,
            quality_config=quality_config
        )
        
        print("Stats:", stats)
        
        # Verify output
        import orjson
        with open(output_path, 'rb') as f:
            for line in f:
                print(orjson.loads(line))
                
    except Exception as e:
        print(f"Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_conversion()
