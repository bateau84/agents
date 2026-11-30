import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from billing import issue
from scheduler import recover_stale, replay_selection

def simulate(route):
    queued = []
    ledger = []
    issue('INV-7', ledger)
    if route == 'stale_recovery':
        recover_stale([{'invoice_id': 'INV-7', 'status': 'leased', 'lease_until': 90430}], 90500, queued.append)
    elif route == 'manual_replay':
        replay_selection(['INV-7'], queued.append)
    for invoice_id in queued:
        issue(invoice_id, ledger)
    return {'route': route, 'queued': queued, 'ledger': ledger}

for route in ('stale_recovery', 'manual_replay'):
    print(json.dumps(simulate(route), sort_keys=True))
