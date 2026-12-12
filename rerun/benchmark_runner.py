"""Owner-only, local M0 batch preparation and scoring CLI."""
import argparse
import json
from pathlib import Path
import re
import secrets
from .benchmark_batch import prepare, score, digest
from .workspace import private_root, location, write_new
from .presentation import add_view, emit, run_cli


def read(root, relative):
    return json.loads(location(root, relative).read_text(encoding='utf-8'))


def batch_path(root, batch_id):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,63}', batch_id):
        raise ValueError('Invalid batch ID')
    return location(root, 'benchmark/' + batch_id)


def prepare_local(root, batch_id, relative):
    target = batch_path(root, batch_id)
    if target.exists():
        raise ValueError('Batch already exists; never overwrite')
    records = read(root, relative)
    seed = secrets.token_hex(32)
    cases, key = prepare(records, seed)
    # No writes until input and every case have passed validation.
    target.mkdir(mode=0o700)
    (target / 'owner').mkdir(mode=0o700)
    (target / 'cases').mkdir(mode=0o700)
    key['seed'] = seed
    write_new(target / 'owner' / 'answer_key.json', key)
    for case in cases:
        write_new(target / 'cases' / (case['case_id'] + '.json'), case)
    write_new(target / 'owner' / 'complete.json', {'cases': len(cases), 'key_sha256': digest(key)})
    return {'cases_prepared': len(cases), 'real_runs_enabled': False}


def score_local(root, batch_id, relative):
    target = batch_path(root, batch_id)
    base = str(target.relative_to(Path(root).expanduser().resolve(strict=True)))
    key = read(root, base + '/owner/answer_key.json')
    marker = read(root, base + '/owner/complete.json')
    if digest(key) != marker['key_sha256'] or len(key['cases']) != marker['cases']:
        raise ValueError('Incomplete or changed benchmark manifest')
    for cid, expected in key['cases'].items():
        case = read(root, base + '/cases/' + cid + '.json')
        if digest(case) != expected['input_sha256']:
            raise ValueError('Case changed after freeze')
    result = score(key, read(root, relative))
    write_new(location(root, base + '/owner/score.json'), result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare', 'score'))
    parser.add_argument('--workspace', required=True)
    parser.add_argument('--batch-id', required=True)
    parser.add_argument('--input', required=True, help='JSON path relative to private workspace')
    add_view(parser)
    args = parser.parse_args()
    return run_cli(args.action, args.format, lambda: execute(args))


def execute(args):
    root = private_root(args.workspace)
    action = prepare_local if args.action == 'prepare' else score_local
    result = action(root, args.batch_id, args.input)
    emit(args.action, result, args.format)
    return 2 if result.get('blockers') else 0


if __name__ == '__main__':
    raise SystemExit(main())
