import os
import time
import json
from typing import Dict, Any, Callable, Optional, List
from src.log_utils.logger import get_logger
from src.io.json_stream import read_json_stream, read_jsonl_stream
from src.io.parquet_writer import ParquetBatchWriter, read_parquet_stream
from src.cleaning.rules import RuleCleaner
from src.cleaning.normalize import normalize_content
from src.cleaning.audit import AuditScanner
from src.quality.dedup import ExactDeduplicator
from src.quality.filters import QualityFilter
import orjson

class StreamConverter:
    def __init__(self):
        self.logger = get_logger()
        self.rule_cleaner = RuleCleaner()
        self.audit_scanner = AuditScanner()
        self.deduplicator = ExactDeduplicator()
        # Quality filter needs config, we'll set it per run or default
        self.quality_filter = QualityFilter() 

    def convert(self, 
                input_path: str, 
                output_path: str, 
                input_format: str, 
                output_format: str,
                cleaning_config: Dict[str, Any] = None,
                quality_config: Dict[str, Any] = None,
                audit_config: Dict[str, Any] = None,
                mapping_config: Dict[str, Any] = None,
                batch_size: int = 10000,
                progress_callback: Callable[[int, Dict], None] = None) -> Dict[str, Any]:
        
        stats = {
            "total": 0,
            "processed": 0,
            "dropped_quality": 0,
            "dropped_dedup": 0,
            "audit_matches": {},
            "errors": 0
        }

        # Setup configs
        cleaning_enabled = cleaning_config.get("enabled", False) if cleaning_config else False
        quality_enabled = quality_config.get("enabled", False) if quality_config else False
        audit_enabled = audit_config.get("enabled", False) if audit_config else False
        mapping_enabled = mapping_config.get("enabled", False) if mapping_config else False
        
        text_fields = cleaning_config.get("text_fields", ["text", "content", "prompt", "response"]) if cleaning_config else ["text", "content"]

        # Re-init quality filter if config provided
        if quality_enabled and quality_config:
            min_len = int(quality_config.get("min_len", 10))
            max_len = int(quality_config.get("max_len", -1))
            self.quality_filter = QualityFilter(min_len=min_len, max_len=max_len)

        # Setup Writer
        writer = None
        file_handle = None
        
        try:
            if output_format == "parquet":
                writer = ParquetBatchWriter(output_path, batch_size=batch_size)
            elif output_format == "jsonl":
                file_handle = open(output_path, "wb")
            elif output_format == "json":
                file_handle = open(output_path, "wb")
                file_handle.write(b'[\n')
            
            first_item_written = False

            # Select Reader
            reader = None
            if input_format == "json":
                reader = read_json_stream(input_path)
            elif input_format == "jsonl":
                reader = read_jsonl_stream(input_path)
            elif input_format == "parquet":
                reader = read_parquet_stream(input_path, batch_size=batch_size)
            else:
                raise ValueError(f"Unsupported input format: {input_format}")

            # Process Stream
            for record in reader:
                if not isinstance(record, dict):
                    continue
                    
                stats["total"] += 1
                
                processed_record = record.copy()
                should_drop = False
                
                # 1. Cleaning
                if cleaning_enabled:
                    for field in text_fields:
                        if field in processed_record and isinstance(processed_record[field], str):
                            text = processed_record[field]
                            # Normalize
                            text = normalize_content(text)
                            # Apply Rules
                            enabled_rules = cleaning_config.get("rules", None)
                            if enabled_rules:
                                enabled_rules = set(enabled_rules)
                            text = self.rule_cleaner.clean(text, enabled_rules=enabled_rules)
                            
                            processed_record[field] = text

                # 2. Quality Control
                if quality_enabled:
                    for field in text_fields:
                        if field in processed_record and isinstance(processed_record[field], str):
                            text = processed_record[field]
                            if self.quality_filter.is_low_quality(text):
                                stats["dropped_quality"] += 1
                                should_drop = True
                                break
                            
                            if self.deduplicator.is_duplicate(text):
                                stats["dropped_dedup"] += 1
                                should_drop = True
                                break
                    if should_drop:
                        continue

                # 3. Audit
                if audit_enabled:
                    for field in text_fields:
                        if field in processed_record and isinstance(processed_record[field], str):
                            res = self.audit_scanner.scan(processed_record[field])
                            if res:
                                for k, v in res.items():
                                    stats["audit_matches"][k] = stats["audit_matches"].get(k, 0) + len(v)
                                
                                if audit_config.get("drop_sensitive", False):
                                    should_drop = True
                                    break
                    if should_drop:
                        continue

                # 4. Format Mapping (Alpaca)
                if mapping_enabled:
                    mapping_rules = mapping_config.get("mapping", {})
                    new_record = {
                        "instruction": "",
                        "input": "",
                        "output": "",
                        "system": ""
                    }
                    
                    # Map fields
                    for target_key in ["instruction", "input", "output", "system"]:
                        src_key = mapping_rules.get(target_key, "")
                        if src_key and src_key in processed_record:
                            val = processed_record[src_key]
                            new_record[target_key] = str(val) if val is not None else ""
                    
                    processed_record = new_record

                # Write
                stats["processed"] += 1
                
                if output_format == "parquet":
                    writer.write(processed_record)
                elif output_format == "jsonl":
                    file_handle.write(orjson.dumps(processed_record, option=orjson.OPT_APPEND_NEWLINE))
                elif output_format == "json":
                    if first_item_written:
                        file_handle.write(b',\n')
                    
                    # Use json module for better pretty printing (indent=2 for fields)
                    # And we add 2 spaces prefix to each line to indent the object inside the list
                    json_str = json.dumps(processed_record, indent=2, ensure_ascii=False)
                    indented_str = '\n'.join('  ' + line for line in json_str.split('\n'))
                    file_handle.write(indented_str.encode('utf-8'))
                    first_item_written = True

                if progress_callback and stats["total"] % 100 == 0:
                    progress_callback(stats["total"], stats)

        except Exception as e:
            self.logger.error(f"Conversion error: {e}")
            stats["errors"] += 1
            # Don't raise immediately if we want to return partial stats, but for critical error, raise
            raise e
        finally:
            # Close Writers
            if output_format == "parquet" and writer:
                writer.close()
            
            if file_handle:
                if output_format == "json":
                    file_handle.write(b'\n]')
                file_handle.close()
            
            # Reset dedup
            self.deduplicator.reset()

        return stats
