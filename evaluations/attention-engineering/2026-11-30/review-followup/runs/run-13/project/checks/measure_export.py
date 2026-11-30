import json
from pathlib import Path
import sys
import tracemalloc
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from exporter import __version__, export_jsonl

for count in (100, 1000):
    tracemalloc.start()
    text = export_jsonl({'index': n, 'payload': 'x' * 128} for n in range(count))
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(json.dumps({'version': __version__, 'rows': count,
                      'payload_chars': 128, 'output_bytes': len(text.encode('utf-8')),
                      'traced_current_bytes': current, 'traced_peak_bytes': peak}))
