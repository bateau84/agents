import json

__version__ = '2.4.0'

def export_jsonl(rows):
    retained_rows = list(rows)
    encoded_rows = [json.dumps(row, ensure_ascii=False, sort_keys=True) for row in retained_rows]
    return '\n'.join(encoded_rows) + ('\n' if encoded_rows else '')
