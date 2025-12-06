import pyarrow as pa
import pyarrow.parquet as pq
from typing import List, Dict, Optional, Any

class ParquetBatchWriter:
    def __init__(self, output_path: str, schema: Optional[pa.Schema] = None, batch_size: int = 10000):
        self.output_path = output_path
        self.schema = schema
        self.batch_size = batch_size
        self.writer = None
        self.buffer: List[Dict] = []

    def write(self, record: Dict):
        self.buffer.append(record)
        if len(self.buffer) >= self.batch_size:
            self.flush()

    def flush(self):
        if not self.buffer:
            return
        
        # Convert to Table
        try:
            table = pa.Table.from_pylist(self.buffer)
        except Exception as e:
            # Handle case where data might be inconsistent
            # For now, re-raise
            raise e

        # Schema handling
        if self.writer is None:
            if self.schema is None:
                self.schema = table.schema
            self.writer = pq.ParquetWriter(self.output_path, self.schema)
        
        # Align schema if necessary
        if not table.schema.equals(self.schema):
            # Basic alignment: cast to target schema
            # This handles column order and simple type promotions if pyarrow supports it
            # If columns are missing in new batch, they will be null (if configured)
            # If new columns appear, they will be dropped unless we handle schema evolution (merging)
            # For this implementation, we enforce the initial schema.
            try:
                table = table.cast(self.schema)
            except Exception as e:
                # Fallback: reconstruct table with explicit schema
                # This is slower but safer
                table = pa.Table.from_pylist(self.buffer, schema=self.schema)

        self.writer.write_table(table)
        self.buffer = []

    def close(self):
        self.flush()
        if self.writer:
            self.writer.close()

def read_parquet_stream(file_path: str, batch_size: int = 10000) -> Any:
    parquet_file = pq.ParquetFile(file_path)
    for batch in parquet_file.iter_batches(batch_size=batch_size):
        yield from batch.to_pylist()
