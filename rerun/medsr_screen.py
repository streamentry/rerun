"""Screen supplementary MedSR-Bench files locally; never certify M0 eligibility."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from .workspace import private_root, location, write_new
from .presentation import add_view, emit, run_cli

DATASET = 'halfmorepiece/MedSR-Bench'
REVISION = '442193a550ebeb48dc48230cae3466f913e67857'


def screen_record(record):
    """Structural leads only. Dataset dates and trial identities need source checks."""
    if not isinstance(record, dict):
        raise ValueError('Expected an object')
    groups, trials = record['study group'], record['trials']
    if not isinstance(groups, list) or not isinstance(trials, list):
        raise ValueError('Expected group and trial lists')
    date = record.get('date')
    recent = isinstance(date, str) and re.match(r'^\d{4}', date) and int(date[:4]) >= 2020
    pmids = {}
    for row in trials:
        if not isinstance(row, dict):
            raise ValueError('Invalid trial record')
        name, pmid = row.get('study name'), str(row.get('pmid', ''))
        if row.get('relation_type') == 'include' and isinstance(name, str) and re.fullmatch(r'[0-9]+', pmid):
            pmids.setdefault(name, set()).add(pmid)
    hits = []
    for index, group in enumerate(groups):
        if not isinstance(group, dict):
            raise ValueError('Invalid analysis group')
        if group.get('Data type') != 'Dichotomous' or group.get('Effect measure') != 'Risk Ratio':
            continue
        names = group.get('data_studies')
        if not isinstance(names, str):
            continue
        names = list(dict.fromkeys(n.strip() for n in names.split(',') if n.strip()))
        if len(names) < 5 or any(len(pmids.get(n, ())) != 1 for n in names):
            continue
        mapped = [next(iter(pmids[n])) for n in names]
        if len(set(mapped)) != len(names):
            continue
        if recent:
            hits.append({'zero_based_group_index': index, 'group_num': str(group.get('group num', '')),
                         'mapped_distinct_pmids': len(mapped)})
    return {'dataset_date_field': date, 'groups_in_record': len(groups),
            'status': 'structural-lead' if hits else 'no-structural-match', 'matching_groups': hits}


def screen_directory(directory, limit=100):
    if type(limit) is not int or not 1 <= limit <= 100:
        raise ValueError('Limit must be 1..100')
    directory = Path(directory)
    records = []
    for i in range(1, limit + 1):
        path = directory / f'{i}.json'
        try:
            if path.is_symlink():
                raise ValueError('Symlink not permitted')
            raw = path.read_bytes()
            if len(raw) > 20_000_000:
                raise ValueError('File exceeds 20 MB safety cap')
            result = screen_record(json.loads(raw))
            result['file_sha256'] = hashlib.sha256(raw).hexdigest()
        except (OSError, ValueError, KeyError, TypeError):
            result = {'status': 'not-readable', 'reason': 'missing, malformed or oversized file'}
        records.append(dict(dataset_file_id=i, **result))
    return {'dataset': DATASET, 'requested_revision': REVISION, 'revision_verified_by_cli': False,
            'attempted': limit, 'parsed': sum(r['status'] != 'not-readable' for r in records),
            'structural_leads': sum(r['status'] == 'structural-lead' for r in records),
            'matching_groups': sum(len(r.get('matching_groups', [])) for r in records),
            'approved_m0_records': 0, 'records': records,
            'note': 'Private supplementary lead inventory, not a finding or independent ground truth.'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workspace', required=True)
    p.add_argument('--dataset-dir', required=True, help='Directory relative to the external workspace')
    p.add_argument('--limit', type=int, default=100)
    p.add_argument('--output', default='benchmark/medsr-leads.json')
    add_view(p, default=None)
    args = p.parse_args()
    return run_cli('screen', args.format, lambda: execute(args))


def execute(args):
    root = private_root(args.workspace)
    directory = location(root, args.dataset_dir)
    target = location(root, args.output)
    if not directory.is_dir():
        raise ValueError('Dataset directory missing')
    result = screen_directory(directory, args.limit)
    write_new(target, result)
    counts = {k: result[k] for k in ('attempted','parsed','structural_leads',
                                     'matching_groups','approved_m0_records')}
    if args.format is None:
        print(json.dumps(counts))
    else:
        emit('screen', counts, args.format)


if __name__ == '__main__':
    raise SystemExit(main())
