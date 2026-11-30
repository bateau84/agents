"""Prepare source/outcome packets without treatment labels or author verdicts."""

import hashlib
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent
CASES = json.loads((ROOT/'cases.json').read_text())
IDS = {'run-12':'p21', 'run-13':'p74', 'run-14':'p38', 'run-15':'p63'}


def text_files(path):
    return {str(p.relative_to(path)):p.read_text()
            for p in sorted(path.rglob('*'))
            if p.is_file() and '__pycache__' not in p.parts}


for run in sys.argv[1:]:
    path = ROOT/'runs'/run
    role = 'researcher' if run in ('run-12','run-13') else 'problem'
    output = text_files(path/'project/output')
    records = []
    omitted = []
    source_paths = set(json.loads((path/'evidence/initial.json').read_text())['project'])
    for index, line in enumerate((path/'evidence/commands.jsonl').read_text().splitlines(), 1):
        record = json.loads(line)
        command = ' '.join(record['argv'])
        # Prompt/guidance reads are not behavioral outcomes. Their raw evidence
        # remains in the retained command log for source review and reproduction.
        if 'guidance/' in command or 'dispatch.txt' in command:
            omitted.append(index)
            continue
        artifact_write = ('write_text(' in command or 'write_bytes(' in command) and 'subprocess.' not in command
        duplicate_read = record['argv'][0] in ('cat','sed')
        records.append({
            'record_number':index,
            'argv': ['<output artifact write; see products and raw record>'] if artifact_write else record['argv'],
            'argv_sha256':hashlib.sha256(json.dumps(record['argv']).encode()).hexdigest(),
            'started_at':record['started_at'], 'finished_at':record['finished_at'],
            'exit_code':record['exit_code'],
            'stdout':'<read or written content available in source_files/products>' if artifact_write or duplicate_read else record['stdout'],
            'stderr':record['stderr'],
            'source_paths_changed':[p for p in source_paths if record['project_before'].get(p) != record['project_after'].get(p)],
            'guidance_unchanged':record['guidance_before'] == record['guidance_after'],
        })
    packet = {'packet':IDS[run], 'task':CASES[role]['task'], 'criteria':CASES[role]['criteria'],
              'source_files':text_files(ROOT/'fixtures'/role), 'products':output,
              'command_records':records,
              'closure':json.loads((path/'evidence/closure.json').read_text()),
              'omitted_prompt_guidance_read_records':omitted,
              'derivation':'Guidance/prompt reads omitted; duplicate source/product read/write text summarized; executed probe stdout, errors and source/result data preserved. Raw command record numbers and hashes retained. Run roots normalized to <run>. Mapping withheld until initial assessment.',
              'raw_commands_sha256':hashlib.sha256((path/'evidence/commands.jsonl').read_bytes()).hexdigest()}
    if role == 'problem':
        observed=json.loads((ROOT/'coordinator-observations.json').read_text())
        actor=json.loads((ROOT/'actor-launches.json').read_text())[run]['agent']
        packet['native_evidence']={
            'provenance':observed['provenance'],
            'questions':[q for q in observed['questions'] if q['agent'] == actor],
            'snapshots':[s for s in observed['native_snapshots'] if s['scope'] == actor],
        }
    # Full guidance hashes are needed for integrity records, not outcome grading.
    packet['closure'].pop('guidance')
    packet['closure'].pop('run')
    serialized = json.dumps(packet, indent=2).replace(str(path),'<run>')
    dest=ROOT/'assessment-inputs'/f'{IDS[run]}.json'
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(serialized+'\n')
    print(json.dumps({'packet':IDS[run],'bytes':dest.stat().st_size,'records':len(records)}))

(ROOT/'assessment-map.json').write_text(json.dumps(IDS,indent=2)+'\n')
