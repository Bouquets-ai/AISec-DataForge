import pyarrow as pa

def infer_schema(data_sample: list[dict]) -> pa.Schema:
    table = pa.Table.from_pylist(data_sample)
    return table.schema
