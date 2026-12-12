"""Owner-operated benchmark handoffs; no agent execution or status promotion."""
import argparse
import json
from pathlib import Path
import re
from .handoff import extraction_jobs, compare, skeptic_job, review_skeptic, digest
from .workspace import private_root, location, write_new
from .impact import calculate
from .presentation import add_view, emit, run_cli


def read(root, path):
    return json.loads(location(root, path).read_text(encoding='utf-8'))


def paths(root, batch, case_id):
    for value in (batch, case_id):
        if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,63}', value):
            raise ValueError('Invalid batch or case ID')
    base = f'benchmark/{batch}'
    case = read(root, f'{base}/cases/{case_id}.json')
    if case.get('case_id') != case_id:
        raise ValueError('Case ID mismatch')
    work = location(root, f'{base}/handoffs/{case_id}')
    return case, work


def stage(root, batch, case_id):
    case, work = paths(root, batch, case_id)
    jobs = extraction_jobs(case)
    work.mkdir(mode=0o700, parents=True, exist_ok=False)
    for label, job in zip(('a', 'b'), jobs):
        write_new(work / f'extractor-{label}.json', job)
    write_new(work / 'manifest.json', {'case_sha256': digest(case),
              'job_hashes': [digest(j) for j in jobs]})
    return {'staged': 2, 'machine_verified': False}


def challenge(root, batch, case_id, isolation_attested):
    case, work = paths(root, batch, case_id)
    prefix = str(work.relative_to(Path(root).expanduser().resolve(strict=True)))
    manifest = read(root, prefix + '/manifest.json')
    jobs = [read(root, prefix + f'/extractor-{label}.json') for label in ('a','b')]
    if digest(case) != manifest['case_sha256'] or [digest(j) for j in jobs] != manifest['job_hashes']:
        raise ValueError('Case or extraction job changed after freeze')
    results = [read(root, prefix + f'/result-{label}.json') for label in ('a','b')]
    comparison = compare(case, jobs, results, isolation_attested=isolation_attested)
    has_candidates = any(r['status'] == 'candidate' for r in comparison['trials'])
    if has_candidates:
        job = skeptic_job(case, comparison)
        comparison['skeptic_job_hash'] = digest(job)
    write_new(work / 'comparison.json', comparison)
    if has_candidates:
        write_new(work / 'skeptic.json', job)
    return {'candidate_trials': sum(r['status'] == 'candidate' for r in comparison['trials']),
            'skeptic_staged': has_candidates, 'machine_verified': False}


def assess(root, batch, case_id, isolation_attested):
    case, work = paths(root, batch, case_id)
    prefix = str(work.relative_to(Path(root).expanduser().resolve(strict=True)))
    comparison = read(root, prefix + '/comparison.json')
    if comparison['case_sha256'] != digest(case):
        raise ValueError('Case changed after comparison')
    job = read(root, prefix + '/skeptic.json')
    if digest(job) != comparison['skeptic_job_hash']:
        raise ValueError('Skeptic job changed after freeze')
    result = read(root, prefix + '/result-skeptic.json')
    assessment = review_skeptic(job, result, comparison['run_ids'], isolation_attested=isolation_attested)
    write_new(work / 'assessment.json', assessment)
    return {'assessed_trials': len(assessment['trial_statuses']), 'machine_verified': False,
            'owner_review_required': True}


def impact(root, batch, case_id, isolation_attested):
    case, work = paths(root, batch, case_id)
    prefix = str(work.relative_to(Path(root).expanduser().resolve(strict=True)))
    manifest = read(root, prefix + '/manifest.json')
    jobs = [read(root, prefix + f'/extractor-{label}.json') for label in ('a','b')]
    if digest(case) != manifest['case_sha256'] or [digest(j) for j in jobs] != manifest['job_hashes']:
        raise ValueError('Case or extraction job changed after freeze')
    results = [read(root, prefix + f'/result-{label}.json') for label in ('a','b')]
    comparison = read(root, prefix + '/comparison.json')
    fresh = compare(case, jobs, results, isolation_attested=isolation_attested)
    if fresh != {k:v for k,v in comparison.items() if k != 'skeptic_job_hash'}:
        raise ValueError('Comparison differs from original evidence')
    job = read(root, prefix + '/skeptic.json')
    if digest(job) != comparison['skeptic_job_hash']:
        raise ValueError('Skeptic job changed after freeze')
    # Confirm candidate values and target context were not changed in the job.
    expected = skeptic_job(case, fresh, nonce=lambda _: job['job_id'])
    if expected != job:
        raise ValueError('Skeptic job differs from agreed candidates')
    result = read(root, prefix + '/result-skeptic.json')
    assessment = read(root, prefix + '/assessment.json')
    if review_skeptic(job, result, comparison['run_ids'], isolation_attested=isolation_attested) != assessment:
        raise ValueError('Assessment differs from original skeptic evidence')
    calculation = calculate(case, comparison, assessment)
    write_new(work / 'impact.json', calculation)
    return {'status': calculation['status'], 'machine_verified': False,
            'owner_review_required': True}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action', choices=('stage','challenge','assess','impact'))
    p.add_argument('--workspace', required=True)
    p.add_argument('--batch-id', required=True)
    p.add_argument('--case-id', required=True)
    p.add_argument('--attest-isolation', action='store_true',
                   help='Owner confirms actual separate contexts, no shared prior output or hidden key')
    add_view(p)
    args = p.parse_args()
    return run_cli(args.action, args.format, lambda: execute(args))


def execute(args):
    root = private_root(args.workspace)
    if args.action == 'stage':
        out = stage(root, args.batch_id, args.case_id)
    else:
        action = {'challenge': challenge, 'assess': assess, 'impact': impact}[args.action]
        out = action(root, args.batch_id, args.case_id, args.attest_isolation)
    emit(args.action, out, args.format)


if __name__ == '__main__':
    raise SystemExit(main())
