"""Blinded mutation and scoring primitives, not an extraction agent."""
import copy
import hashlib
import json
import random
from .stats import pool, reproduce, CELLS


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                    allow_nan=False).encode()).hexdigest()


def planted_pair(clean, seed):
    """Return clean and mutated reported analyses plus a separate answer key.

    Caller must supply human-adjudicated clean input. Never ship the key to an agent.
    Preserve complete source rows in the key; return only the reported data to agents.
    """
    if reproduce(clean)['status'] != 'calculation-only' or clean['reported_trials'] != clean['corrected_trials']:
        raise ValueError('Need reproducible, equal reported and adjudicated source rows')
    rows = clean['reported_trials']
    rng = random.Random(seed)
    options = []
    for i, row in enumerate(rows):
        for field in ('treatment_events', 'control_events'):
            original = row[field]
            total = row[field.replace('events', 'total')]
            for new in {int(str(original)[::-1]), original+1, original-1}:
                if new != original and 0 < new < total:
                    options.append((i, field, new))
    if not options:
        raise ValueError('No supported valid mutation')
    i, field, new = rng.choice(sorted(options))
    before = {k: copy.deepcopy(clean[k]) for k in ('effect', 'method', 'confidence', 'independent_two_arm', 'published', 'reported_trials')}
    if 'continuity_correction' in clean:
        before['continuity_correction'] = clean['continuity_correction']
    before['reported_trials'] = [{k: row[k] for k in ('id', *CELLS)} for row in rows]
    changed = copy.deepcopy(before)
    old = changed['reported_trials'][i][field]
    changed['reported_trials'][i][field] = new
    result = pool(changed['reported_trials'], changed['method'], changed['confidence'])
    changed['published'] = {k: format(result[k], '.10f') for k in ('rr', 'lower', 'upper')}
    changed['published']['significant'] = result['lower'] > 1 or result['upper'] < 1
    check = dict(changed, corrected_trials=copy.deepcopy(rows))
    if reproduce(check)['status'] != 'calculation-only':
        raise ValueError('Synthetic baseline cannot reproduce')
    # Recompute the clean display at the same precision; otherwise formatting leaks labels.
    base = pool(before['reported_trials'], before['method'], before['confidence'])
    before['published'] = {k: format(base[k], '.10f') for k in ('rr', 'lower', 'upper')}
    before['published']['significant'] = base['lower'] > 1 or base['upper'] < 1
    inputs = [before, changed]
    rng.shuffle(inputs)
    cases = []
    truth = {}
    for idx, item in enumerate(inputs):
        case_id = hashlib.sha256(f'{seed}:{idx}:{digest(item)}'.encode()).hexdigest()[:20]
        cases.append({'case_id': case_id, 'analysis': item})
        truth[case_id] = {'trial_ids': [r['id'] for r in rows],
                          'mutations': ([{'trial_id': rows[i]['id'], 'cell': field,
                                          'source': old, 'reported': new}] if item is changed else []),
                          'input_sha256': digest(item)}
    return cases, truth


def score(truth, predictions):
    """Score trial-level false flags and exact-cell planted recall separately."""
    expected = {(cid, trial) for cid, item in truth.items() for trial in item['trial_ids']}
    clean = {(cid, trial) for cid, item in truth.items() if not item['mutations'] for trial in item['trial_ids']}
    planted = {(cid, m['trial_id'], m['cell'], m['source'])
               for cid, item in truth.items() for m in item['mutations']}
    flags = {'candidate': set(), 'machine-verified': set()}
    checked = set()
    accounted = set()
    unavailable = set()
    for item in predictions:
        key = (item['case_id'], item['trial_id'])
        if key not in expected:
            raise ValueError('Unknown case or trial ID')
        status = item['status']
        accounted.add(key)
        if status not in ('checked', 'not-checkable', 'candidate', 'machine-verified'):
            raise ValueError('Unknown status')
        if status != 'not-checkable':
            checked.add(key)
        else:
            unavailable.add(key)
        if status in flags:
            if item['cell'] not in CELLS or type(item['source']) is not int:
                raise ValueError('Flag requires exact cell and integer source value')
            flag = (*key, item['cell'], item['source'])
            flags['candidate'].add(flag)
            if status == 'machine-verified':
                flags[status].add(flag)
    if checked & unavailable:
        raise ValueError('Conflicting checkability statuses')
    result = {'accounted_trials': len(accounted), 'clean_trials': len(clean), 'clean_checked': len(clean & checked),
              'all_trials': len(expected), 'all_checked': len(checked),
              'planted_cells': len(planted)}
    for label, values in flags.items():
        false_trials = {(c, t) for c, t, _, _ in values} & clean
        result[label] = {'clean_flagged_trials': len(false_trials),
                         'clean_flag_rate_all': len(false_trials)/len(clean) if clean else None,
                         'clean_flag_rate_checked': len(false_trials)/len(clean & checked) if clean & checked else None,
                         'planted_detected': len(values & planted),
                         'planted_recall': len(values & planted)/len(planted) if planted else None}
    rate = result['machine-verified']['clean_flag_rate_checked']
    result['stop'] = rate is None or rate > 0.10 or accounted != expected
    result['owner_approval_required'] = True
    return result
