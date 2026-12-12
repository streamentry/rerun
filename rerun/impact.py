"""Reproduce baseline and assess only agreed, challenged candidate corrections."""
import copy
from .stats import reproduce, CELLS
from .handoff import digest

READY = 'candidate-awaiting-numerical-and-owner-review'


def calculate(case, comparison, assessment):
    if comparison.get('case_sha256') != digest(case):
        raise ValueError('Comparison not bound to case')
    data = copy.deepcopy(case['analysis'])
    original = data['reported_trials']
    data['corrected_trials'] = copy.deepcopy(original)
    baseline = reproduce(data)
    if baseline['status'] != 'calculation-only':
        return {'status': 'cannot-reproduce-baseline', 'baseline_check': baseline,
                'machine_verified': False}
    rows = {r['id']: r for r in data['corrected_trials']}
    seen = set()
    candidates = {r['trial_id'] for r in comparison['trials'] if r['status'] == 'candidate'}
    statuses = assessment['trial_statuses']
    if set(statuses) != candidates or assessment.get('machine_verified') is not False:
        raise ValueError('Skeptic accounting missing or inconsistent')
    edits = []
    for trial in comparison['trials']:
        tid = trial['trial_id']
        if tid not in rows or tid in seen:
            raise ValueError('Duplicate or unknown trial')
        seen.add(tid)
        if trial['status'] != 'candidate' or statuses[tid] != READY:
            continue
        fields = set()
        for change in trial['changes']:
            k, old, new = change['cell'], change['reported'], change['source']
            if (k not in CELLS or k in fields or type(old) is not int or type(new) is not int
                    or rows[tid][k] != old or old == new):
                raise ValueError('Invalid or stale agreed cell correction')
            fields.add(k)
            rows[tid][k] = new
            edits.append(dict(trial_id=tid, **change))
    if seen != set(rows):
        raise ValueError('Incomplete trial accounting')
    if not edits:
        return {'status': 'no-unexplained-agreed-corrections', 'machine_verified': False}
    result = reproduce(data)
    # Individual trial correction is the coherent group of cells from that trial;
    # independent cell edits can produce impossible counts or mismatched arms.
    individual = []
    for tid in sorted({e['trial_id'] for e in edits}):
        one = copy.deepcopy(data)
        one['corrected_trials'] = [copy.deepcopy(rows[r['id']] if r['id'] == tid else r) for r in original]
        individual.append({'trial_id': tid, 'calculation': reproduce(one)})
    return {'status': 'calculation-only', 'analysis': data, 'calculation': result,
            'corrections': edits, 'individual_trial_impacts': individual,
            'comparison_sha256': digest(comparison), 'assessment_sha256': digest(assessment),
            'unresolved_trials': [r['trial_id'] for r in comparison['trials'] if r['status'] in ('unresolved','not-checkable') or statuses.get(r['trial_id']) == 'unresolved'],
            'machine_verified': False, 'owner_review_required': True}
