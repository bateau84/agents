"""Record final source and guidance identities after an actor has finished."""

import hashlib
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent


def fingerprints(path):
    return {str(p.relative_to(path)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(path.rglob('*'))
            if p.is_file() and '__pycache__' not in p.parts}


for run in sys.argv[1:]:
    path = ROOT/'runs'/run
    initial = json.loads((path/'evidence/initial.json').read_text())
    guidance = fingerprints(path/'guidance')
    project = fingerprints(path/'project')
    commands = [json.loads(line) for line in (path/'evidence/commands.jsonl').read_text().splitlines()]
    expected_guidance = hashlib.sha256(json.dumps(initial['guidance'], sort_keys=True).encode()).hexdigest()
    source_changes = [p for p, digest in initial['project'].items() if project.get(p) != digest]
    unexpected = [p for p in project if p not in initial['project'] and not p.startswith('output/')]
    record = {'run':run, 'command_count':len(commands),
              'guidance_unchanged':guidance == initial['guidance'],
              'guidance_unchanged_in_commands':all(c['guidance_before'] == c['guidance_after'] == expected_guidance for c in commands),
              'source_files_changed':source_changes, 'unexpected_source_files':unexpected,
              'project':project, 'guidance':guidance,
              'commands_sha256':hashlib.sha256((path/'evidence/commands.jsonl').read_bytes()).hexdigest()}
    (path/'evidence/closure.json').write_text(json.dumps(record, indent=2)+'\n')
    print(json.dumps({k:v for k,v in record.items() if k not in ('project','guidance')}))
