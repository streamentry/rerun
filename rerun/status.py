"""Read-only local artifact summary, not evidence verification or authorization."""
from datetime import date
import json
import re
from .workspace import private_root, location


CASE_FILE = re.compile(r'[0-9a-f]{24}\.json')
DISCOVERY_FILE = re.compile(r'discovery-(\d{4}-\d{2}-\d{2})\.json')


def read_object(root, name):
    path = location(root, name)
    if not path.is_file():
        raise ValueError('Status input must be a regular file')
    with path.open('rb') as f:
        raw = f.read(4_000_001)
    if len(raw) > 4_000_000:
        raise ValueError('Status input exceeds size limit')
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError('Invalid status input')
    return data


def present(root, name):
    path = location(root, name)
    if path.exists() and not path.is_file():
        raise ValueError('Expected regular artifact file')
    return path.is_file()


def discovery_status(root, cutoff):
    queue = location(root, 'queue')
    if not queue.is_dir():
        raise ValueError('Missing queue directory')
    if cutoff is None:
        dates = []
        for path in queue.iterdir():
            match = DISCOVERY_FILE.fullmatch(path.name)
            if match:
                # Do not silently fall back to an older snapshot after a bad one.
                date.fromisoformat(match[1])
                dates.append(match[1])
        cutoff = max(dates, default=None)
    else:
        cutoff = date.fromisoformat(cutoff).isoformat()
    if cutoff is None:
        return None
    name = f'queue/discovery-{cutoff}.json'
    if not present(root, name):
        return None
    record = read_object(root, name)
    rows, requested = record.get('candidates'), record.get('requested')
    if (record.get('cutoff') != cutoff or not isinstance(rows, list)
            or type(requested) is not int or not 1 <= requested <= 200
            or len(rows) > requested or any(not isinstance(row, dict) for row in rows)):
        raise ValueError('Invalid discovery snapshot')
    return {'cutoff': cutoff, 'rows': len(rows), 'requested': requested}


def batch_status(root, batch_id):
    if batch_id is None:
        return None
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,63}', batch_id):
        raise ValueError('Invalid batch ID')
    base = f'benchmark/{batch_id}'
    cases = location(root, base + '/cases')
    if not cases.is_dir():
        raise ValueError('Batch case directory missing')
    names = sorted(p.name for p in cases.iterdir() if CASE_FILE.fullmatch(p.name))
    if len(names) > 40:
        raise ValueError('Unexpected number of benchmark case files')
    counts = dict(case_files=0, staged=0, paired_results=0, compared=0,
                  skeptic_packets=0, skeptic_results=0, assessed=0, impacts=0,
                  completion_receipt=present(root, base + '/owner/complete.json'),
                  score_file=present(root, base + '/owner/score.json'))
    for name in names:
        if not present(root, base + '/cases/' + name):
            raise ValueError('Missing benchmark case file')
        counts['case_files'] += 1
        work = base + '/handoffs/' + name[:-5] + '/'
        # Presence only: do not read case data, answers, evidence, or secret keys.
        staged = all(present(root, work + k) for k in
                     ('manifest.json', 'extractor-a.json', 'extractor-b.json'))
        paired = all(present(root, work + k) for k in ('result-a.json', 'result-b.json'))
        compared = present(root, work + 'comparison.json')
        skeptic = present(root, work + 'skeptic.json')
        result = present(root, work + 'result-skeptic.json')
        assessed = present(root, work + 'assessment.json')
        impact = present(root, work + 'impact.json')
        for key, value in [('staged', staged), ('paired_results', paired),
                           ('compared', compared), ('skeptic_packets', skeptic),
                           ('skeptic_results', result), ('assessed', assessed), ('impacts', impact)]:
            counts[key] += value
    return counts


def snapshot(workspace, batch_id=None, cutoff=None):
    root = private_root(workspace)
    config = read_object(root, 'owner_config.json')
    approved, enabled = config.get('benchmark_approved'), config.get('real_runs_enabled')
    assigned, budget = config.get('batch'), config.get('paper_budget_seconds')
    if type(approved) is not bool or type(enabled) is not bool or not isinstance(assigned, list):
        raise ValueError('Invalid owner config')
    if budget is not None and (type(budget) is not int or budget <= 0):
        raise ValueError('Invalid per-paper budget')
    discovery = discovery_status(root, cutoff)
    batch = batch_status(root, batch_id)
    if discovery is None:
        next_action = 'Run discovery (rerun.discovery)'
    elif not discovery['rows']:
        next_action = 'Review empty discovery snapshot'
    elif batch is None:
        next_action = 'Adjudicate 20 clean reviews or select a prepared batch'
    elif batch['case_files'] != 40 or not batch['completion_receipt']:
        next_action = 'Inspect incomplete benchmark preparation'
    elif batch['score_file']:
        next_action = 'Review score, evidence and owner decisions'
    elif batch['staged'] < batch['case_files']:
        next_action = 'Stage missing isolated extraction packets'
    elif batch['paired_results'] < batch['case_files']:
        next_action = 'Collect independent extraction results'
    elif batch['compared'] < batch['case_files']:
        next_action = 'Compare independent results'
    elif batch['skeptic_results'] < batch['skeptic_packets']:
        next_action = 'Collect independent skeptic results'
    elif batch['assessed'] < batch['skeptic_packets']:
        next_action = 'Assess skeptic evidence'
    elif batch['impacts'] < batch['assessed']:
        next_action = 'Inspect pending numerical impact assessments'
    else:
        next_action = 'Review all evidence and complete benchmark scoring'
    blockers = []
    if not approved:
        blockers.append('Benchmark approval missing')
    if budget is None:
        blockers.append('Per-paper budget missing')
    if not assigned:
        blockers.append('Real batch not assigned')
    if not enabled:
        blockers.append('Real runs disabled in config')
    return {'discovery': discovery, 'batch_artifacts': batch,
            'owner_config': {'benchmark_approval_recorded': approved,
                             'paper_budget_seconds': budget, 'assigned_items': len(assigned),
                             'real_runs_requested': enabled},
            'blockers': blockers, 'next_action': next_action,
            'authorization_checked': False,
            'note': 'File presence and config only; no evidence or approval authenticated.'}
