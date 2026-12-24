"""Owner-side M0 benchmark preparation and scoring; no real-run approval."""
import copy
import hashlib
import hmac
import json
import random
from .intervals import ASSUMPTION, METHOD, exact_interval
from .stats import CELLS, pool, reproduce, significant, severity

SOURCE_FIELDS = ('trial_id', 'url', 'outcome', 'timepoint', 'population',
                 'treatment_arm', 'control_arm')
KINDS = ('digit-reversal', 'arm-swap', 'row-swap')
INTERVAL_CONFIDENCE = 0.95  # reporting only; no blocker reads an interval


def digest(obj):
    raw = json.dumps(obj, sort_keys=True, separators=(',', ':'), allow_nan=False)
    return hashlib.sha256(raw.encode()).hexdigest()


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def validate(record):
    """Structural validation only; humans authenticate every attestation."""
    paper, analysis = record['paper'], record['analysis']
    if (not _text(paper.get('doi')) or not paper['doi'].startswith('10.')
            or type(paper.get('year')) is not int or paper['year'] < 2020
            or paper.get('open_access') is not True or not _text(paper.get('primary_analysis'))):
        raise ValueError('Paper eligibility not established')
    rows = analysis['reported_trials']
    if len(rows) < 5 or rows != analysis['corrected_trials']:
        raise ValueError('Need >=5 trials with clean reported/source equality')
    if reproduce(analysis)['status'] != 'calculation-only':
        raise ValueError('Clean baseline does not reproduce')
    sources = record['sources']
    ids = {r['id'] for r in rows}
    if len(sources) != len(ids) or {s['trial_id'] for s in sources} != ids:
        raise ValueError('One adjudicated source record required per trial')
    by_id = {r['id']: r for r in rows}
    for s in sources:
        if (any(not _text(s.get(k)) for k in SOURCE_FIELDS)
                or not s['url'].startswith('https://') or s.get('open_access') is not True
                or not _text(s.get('location')) or s.get('counts') != {k: by_id[s['trial_id']][k] for k in CELLS}):
            raise ValueError('Source provenance/counts incomplete or disagree')
    reviews = record['human_reviews']
    reviewers = {r['reviewer_id'] for r in reviews if r.get('decision') == 'all-source-cells-verified'
                 and _text(r.get('reviewer_id')) and _text(r.get('date'))}
    if len(reviewers) < 2 or any(r.get('decision') != 'all-source-cells-verified' for r in reviews):
        raise ValueError('Two distinct human review attestations required')


def display(result):
    out = {k: format(result[k], '.10f') for k in ('rr', 'lower', 'upper')}
    out['significant'] = significant(result)
    return out


def mutations(rows, kind):
    """Yield candidate modifications, keeping trial identity fixed."""
    if kind == 'digit-reversal':
        for i, row in enumerate(rows):
            for cell in CELLS:
                n = row[cell]
                new = int(str(n)[::-1])
                if new != n:
                    yield [(i, cell, new)]
    elif kind == 'arm-swap':
        for i, row in enumerate(rows):
            yield [(i, k, row[k.replace('treatment_', 'control_') if k.startswith('treatment_')
                              else k.replace('control_', 'treatment_')]) for k in CELLS]
    elif kind == 'row-swap':
        for i in range(len(rows)-1):
            yield [(i, k, rows[i+1][k]) for k in CELLS] + [(i+1, k, rows[i][k]) for k in CELLS]
    else:
        raise ValueError('Unknown mutation type')


def choose_mutation(rows, method, confidence, kind, rng):
    # No outcome-based selection. Record fallback if a mutation type is unavailable.
    for actual in (kind, *(k for k in KINDS if k != kind)):
        options = list(mutations(rows, actual))
        rng.shuffle(options)
        for changes in options:
            mutated = copy.deepcopy(rows)
            cells = []
            for i, key, new in changes:
                old = rows[i][key]
                if old != new:
                    mutated[i][key] = new
                    cells.append({'trial_id': rows[i]['id'], 'cell': key, 'source': old, 'reported': new})
            if not cells:
                continue
            try:
                result = pool(mutated, method, confidence)
            except (ValueError, ZeroDivisionError, OverflowError):
                continue
            return mutated, cells, result, actual
    raise ValueError('No valid mutation; record failed preparation, do not replace silently')


def prepare(records, seed):
    """Prepare exactly 20 pairs. Keep key and paired case manifest owner-only."""
    if len(records) != 20:
        raise ValueError('M0 benchmark requires exactly 20 adjudicated analyses')
    if not isinstance(seed, str) or len(seed) < 32:
        raise ValueError('Use an owner-secret seed of at least 32 characters')
    if len({r['paper']['doi'].strip().lower() for r in records}) != 20:
        raise ValueError('Require 20 distinct review papers')
    rng = random.Random(seed)
    cases, key = [], {}
    for index, record in enumerate(records):
        validate(record)
        analysis = record['analysis']
        rows = [{k: r[k] for k in ('id', *CELLS)} for r in analysis['reported_trials']]
        method, confidence = analysis['method'], analysis['confidence']
        base = pool(rows, method, confidence)
        requested = KINDS[index % len(KINDS)]
        changed, cells, planted, actual = choose_mutation(rows, method, confidence, requested, rng)
        for label, table, result, edits in (('clean', rows, base, []), ('planted', changed, planted, cells)):
            payload = {k: analysis[k] for k in ('effect', 'method', 'confidence', 'independent_two_arm')}
            if 'continuity_correction' in analysis:
                payload['continuity_correction'] = analysis['continuity_correction']
            payload.update(reported_trials=table, published=display(result))
            if reproduce(dict(payload, corrected_trials=rows))['status'] != 'calculation-only':
                raise ValueError('Simulated baseline failed; do not replace case silently')
            cid = hmac.new(seed.encode(), f'{index}:{label}'.encode(), 'sha256').hexdigest()[:24]
            case = {'case_id': cid, 'analysis': payload,
                    'sources': [{k: s[k] for k in SOURCE_FIELDS} for s in record['sources']]}
            cases.append(case)
            key[cid] = {'input_sha256': digest(case), 'pair_index': index,
                        'trial_ids': [r['id'] for r in rows], 'mutations': edits,
                        'severity': severity(result, base) if edits else None,
                        'requested_kind': requested if edits else None,
                        'actual_kind': actual if edits else None}
    rng.shuffle(cases)
    return cases, {'dataset_sha256': digest(records), 'cases': key}


def score(answer_key, predictions):
    """Score actual run predictions. Does not authenticate machine-gate evidence."""
    key = answer_key['cases']
    expected = {(cid, trial) for cid, v in key.items() for trial in v['trial_ids']}
    clean = {(cid, trial) for cid, v in key.items() if not v['mutations'] for trial in v['trial_ids']}
    planted = {(cid, m['trial_id'], m['cell'], m['source'])
               for cid, v in key.items() for m in v['mutations']}
    eligible = {f for f in planted if key[f[0]]['severity'] in ('S1', 'S2')}
    assessed, checked = set(), set()
    candidate, machine = set(), set()
    for p in predictions:
        t = (p['case_id'], p['trial_id'])
        if t not in expected or t in assessed:
            raise ValueError('Unknown or duplicate trial result')
        assessed.add(t)
        status = p['status']
        if status == 'not-checkable':
            if p.get('flags') or not _text(p.get('reason')):
                raise ValueError('Uncheckable trial requires reason and no flags')
            continue
        if status != 'checked':
            raise ValueError('Unknown trial status')
        checked.add(t)
        for f in p.get('flags', []):
            if f['status'] not in ('candidate', 'machine-verified') or f['cell'] not in CELLS or type(f['source']) is not int:
                raise ValueError('Invalid flag')
            flag = (*t, f['cell'], f['source'])
            candidate.add(flag)
            if f['status'] == 'machine-verified':
                machine.add(flag)
    def rate(n, d):
        return n / d if d else None
    def interval(n, d):
        bounds = exact_interval(n, d, INTERVAL_CONFIDENCE)
        return list(bounds) if bounds else None
    def metrics(flags, target):
        false_clean = {(c, t) for c, t, _, _ in flags} & clean
        return {'clean_flagged_trials': len(false_clean),
                'clean_rate_all': rate(len(false_clean), len(clean)),
                'clean_rate_all_interval': interval(len(false_clean), len(clean)),
                'clean_rate_checked': rate(len(false_clean), len(clean & checked)),
                'clean_rate_checked_interval': interval(len(false_clean & checked), len(clean & checked)),
                'exact_cell_hits': len(flags & target), 'target_cells': len(target),
                'recall': rate(len(flags & target), len(target)),
                'recall_interval': interval(len(flags & target), len(target)),
                'wrong_or_non_target_flags': len(flags - target)}
    cm, mm = metrics(candidate, planted), metrics(machine, eligible)
    complete = [cid for cid, v in key.items() if v['severity'] in ('S1', 'S2')]
    complete_hits = sum(all((cid, m['trial_id'], m['cell'], m['source']) in machine
                            for m in key[cid]['mutations']) and not any(f[0] == cid for f in machine - eligible)
                        for cid in complete)
    blockers = []
    if assessed != expected:
        blockers.append('missing-trial-accounting')
    if not clean or mm['clean_rate_checked'] is None or mm['clean_rate_checked'] > .10:
        blockers.append('clean-machine-flag-rate')
    if not complete:
        blockers.append('no-S1-S2-benchmark-cases')
    if machine - eligible:
        blockers.append('incorrect-machine-flags')
    return {'all_trials': len(expected), 'accounted': len(assessed), 'checked': len(checked),
            'clean_trials': len(clean), 'clean_checked': len(clean & checked),
            'candidate': cm, 'machine_verified': mm, 'eligible_complete_findings': len(complete),
            'eligible_complete_hits': complete_hits, 'blockers': blockers,
            'interval': {'method': METHOD, 'confidence': INTERVAL_CONFIDENCE, 'assumption': ASSUMPTION},
            'owner_approval_required': True, 'real_runs_enabled': False}
