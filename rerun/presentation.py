"""Opt-in terminal views. Presentation never changes a research decision."""
import json
import sys
import unicodedata

ICONS = {'ok': '\u2713', 'wait': '\u25cb', 'stop': '\u26a0',
         'next': '\u2192', 'data': '\u25aa'}


def add_view(parser, default='json'):
    parser.add_argument('--format', choices=('json', 'compact', 'plain'),
                        default=default, help='JSON, icon summary, or text-only summary')


def safe(value):
    return ''.join(c if not unicodedata.category(c).startswith('C') else '?' for c in str(value))


def summary(kind, result, icons=True):
    lines = []

    def line(mark, label, value=None):
        prefix = ICONS[mark] + ' ' if icons else ''
        lines.append(prefix + label + (': ' + safe(value) if value is not None else ''))

    def ratio(n, d):
        return f'{n}/{d}'

    def rate(n):
        return 'Unknown' if n is None else f'{n:.1%}'

    def spread(n, bounds, level):
        if n is None or not bounds:
            return rate(n)
        return f'{rate(n)}, {level:.0%} interval {rate(bounds[0])} to {rate(bounds[1])}'

    def rr(label, values):
        line('data', label, f"RR {values['rr']:.8g} | CI {values['lower']:.8g} to {values['upper']:.8g}")

    def boundary(calculation):
        names = calculation.get('boundary_sensitive')
        if names:
            line('stop', 'Rounds to the null, owner review needed', ', '.join(names))

    status = result.get('status')
    if kind == 'failure':
        line('stop', 'Stopped', result['reason'])
        line('next', 'Next', result['next_action'])
    elif kind == 'guide':
        line('data', 'Rerun | Owner workflow')
        line('next', '1. Discover', 'rerun.discovery')
        line('wait', '2. Human adjudication', '20 eligible clean reviews')
        line('next', '3. Benchmark', 'rerun.benchmark_runner')
        line('next', '4. Independent evidence', 'rerun.handoff_cli')
        line('wait', '5. Owner approval and assigned real batch')
        line('wait', '6. Human review, author notice, disclosure')
        line('stop', 'No real batch before benchmark approval and budget')
        line('data', 'Details', 'docs/EXECUTION_HANDOFF.md')
    elif kind == 'status':
        line('data', 'Rerun | Local status')
        d = result['discovery']
        if d is None:
            line('wait', 'Discovery', 'No snapshot')
        else:
            line('data', 'Discovery metadata', f"{ratio(d['rows'], d['requested'])} ({d['cutoff']})")
        b = result['batch_artifacts']
        if b is None:
            line('wait', 'Benchmark', 'No batch selected')
        else:
            n = b['case_files']
            line('data', 'Case files', ratio(n, 40))
            line('data', 'Staged / paired / compared', ' | '.join(ratio(b[k], n) for k in ('staged', 'paired_results', 'compared')))
            line('data', 'Skeptic results / assessments', ' | '.join(ratio(b[k], b['skeptic_packets']) for k in ('skeptic_results', 'assessed')))
            line('data', 'Impact files', ratio(b['impacts'], b['assessed']))
            for key, label in (('completion_receipt', 'Preparation receipt'), ('score_file', 'Score file')):
                line('data' if b[key] else 'wait', label, 'Present' if b[key] else 'Missing')
        for blocker in result['blockers']:
            line('stop', blocker)
        if not result['blockers']:
            line('wait', 'Config fields set - not approval')
        line('wait', 'Artifact counts only - no verification or authorization')
        line('next', 'Next', result['next_action'])
    elif kind == 'workspace':
        line('ok', 'Workspace created', result['workspace'])
        line('stop', 'Real runs disabled')
        line('next', 'Discover candidate metadata')
    elif kind == 'reproduce':
        if status == 'calculation-only':
            line('ok', 'Baseline reproduced')
            rr('Baseline', result['baseline'])
            rr('Corrected', result['corrected'])
            line('data', 'Provisional severity', result['provisional_severity'])
            boundary(result)
            line('wait', 'Calculation only - not a verified finding')
        else:
            line('stop', 'Baseline not reproduced', result.get('reason', status))
            if 'calculated' in result:
                rr('Calculated', result['calculated'])
            line('wait', 'No verification')
    elif kind == 'discover':
        line('data', 'Candidates saved', ratio(len(result['candidates']), result['requested']))
        skipped = result.get('skipped')
        if isinstance(skipped, dict):
            line('data', 'Rows skipped', f"{skipped.get('missing_or_invalid_pmcid', 0)} no PMCID, "
                 f"{skipped.get('not_open_access', 0)} not open access, {skipped.get('duplicate', 0)} duplicate")
        line('wait', 'Unscreened - eligibility not verified')
        line('next', 'Screen in frozen order')
    elif kind == 'screen':
        line('data', 'Files parsed', ratio(result['parsed'], result['attempted']))
        line('data', 'Structural leads', result['structural_leads'])
        line('data', 'Matching groups', result['matching_groups'])
        line('wait', 'Approved M0 records', result['approved_m0_records'])
        line('wait', 'Supplementary leads only')
    elif kind == 'prepare':
        line('ok', 'Blinded cases prepared', result['cases_prepared'])
        line('stop', 'Real runs disabled')
        line('next', 'Run isolated extractions')
    elif kind == 'score':
        line('data', 'Accounted', ratio(result['accounted'], result['all_trials']))
        line('data', 'Checked', ratio(result['checked'], result['all_trials']))
        line('data', 'Clean checked', ratio(result['clean_checked'], result['clean_trials']))
        info = result.get('interval') or {}
        level = info.get('confidence', 0.95)
        for key, label in (('candidate', 'Candidate'), ('machine_verified', 'Machine-verified labels')):
            metrics = result[key]
            line('data', label + ' recall', f"{ratio(metrics['exact_cell_hits'], metrics['target_cells'])} "
                 f"({spread(metrics['recall'], metrics.get('recall_interval'), level)})")
            line('data', label + ' clean flags (checked)', f"{ratio(metrics['clean_flagged_trials'], result['clean_checked'])} "
                 f"({spread(metrics['clean_rate_checked'], metrics.get('clean_rate_checked_interval'), level)})")
            line('data', label + ' wrong/non-target flags', metrics['wrong_or_non_target_flags'])
        line('data', 'Complete eligible hits', ratio(result['eligible_complete_hits'], result['eligible_complete_findings']))
        if info:
            line('data', 'Intervals', f"{info.get('method')}; {info.get('assumption')}")
        for blocker in result['blockers']:
            line('stop', 'Blocked', blocker)
        if not result['blockers']:
            line('wait', 'No listed scoring blockers - not approval')
        line('stop', 'Real runs disabled; owner approval required')
    elif kind == 'stage':
        line('ok', 'Extraction packets staged', result['staged'])
        line('next', 'Use separate isolated contexts')
        line('wait', 'Not machine-verified')
    elif kind == 'challenge':
        line('data', 'Candidate trials', result['candidate_trials'])
        line('next' if result['skeptic_staged'] else 'wait',
             'Skeptic packet staged' if result['skeptic_staged'] else 'No skeptic packet')
        line('wait', 'Not machine-verified')
    elif kind == 'assess':
        line('data', 'Candidates assessed', result['assessed_trials'])
        line('wait', 'Not machine-verified; owner review required')
        line('next', 'Review evidence before impact calculation')
    elif kind == 'impact':
        if status == 'calculation-only':
            line('data', 'Impact calculated')
            boundary(result.get('calculation', {}))
            single = result.get('individual_trial_impacts', [])
            hidden = sum(bool(i['calculation'].get('boundary_sensitive')) for i in single)
            if hidden:
                line('stop', 'Single-trial results that round to the null, owner review needed', ratio(hidden, len(single)))
        else:
            line('stop', 'Impact not calculated', status)
        line('wait', 'Not machine-verified; owner review required')
        line('data', 'Details', 'impact.json in private handoff directory')
    else:
        raise ValueError('Unknown terminal view')
    return '\n'.join(lines)


def emit(kind, result, mode, stream=None):
    stream = sys.stdout if stream is None else stream
    if mode == 'json':
        text = json.dumps(result, indent=2, allow_nan=False)
    elif mode in ('compact', 'plain'):
        text = summary(kind, result, icons=mode == 'compact')
        encoding = getattr(stream, 'encoding', None)
        if encoding:
            try:
                text.encode(encoding)
            except UnicodeEncodeError:
                text = summary(kind, result, icons=False)
                text = text.encode(encoding, errors='backslashreplace').decode(encoding)
    else:
        raise ValueError('Unknown output format')
    print(text, file=stream)


# Only fixed, non-identifying diagnostics are shown in human-facing error views.
# Never render arbitrary exception text, file contents, or private paths.
EXPECTED_CLI_ERRORS = (OSError, ValueError, TypeError, KeyError, OverflowError, RuntimeError)
KNOWN_REASONS = frozenset({
    'Invalid batch ID', 'Invalid batch or case ID', 'Unsafe workspace path',
    'Workspace must be outside the checkout', 'Workspace must be separate from repository',
    'Workspace must not be inside Git', 'Workspace must not be inside any Git repository',
    'Workspace must be a private directory (chmod 700)',
    'Initialize workspace with python -m rerun init-workspace',
    'Choose a new workspace directory', 'Batch already exists; never overwrite',
    'Discovery snapshot already exists; do not overwrite',
    'Candidate limit must be 1..200', 'Cutoff must be between 2020-01-01 and today',
    'Invalid JSON from Europe PMC', 'Malformed Europe PMC response',
    'Malformed Europe PMC record', 'Europe PMC response too large', 'API response too large',
    'Europe PMC network request failed', 'Europe PMC request exhausted retries',
    'M0 benchmark requires exactly 20 adjudicated analyses', 'Require 20 distinct review papers',
    'Two distinct human review attestations required', 'Paper eligibility not established',
    'Need >=5 trials with clean reported/source equality', 'Clean baseline does not reproduce',
    'Source provenance/counts incomplete or disagree', 'One adjudicated source record required per trial',
    'Incomplete or changed benchmark manifest', 'Case changed after freeze',
    'Case or extraction job changed after freeze', 'Skeptic job changed after freeze',
    'Owner must attest actual context isolation', 'Owner must attest actual skeptic isolation',
    'Stop: source instructions or missing attestation', 'Missing trial accounting',
    'Unsupported estimator; do not substitute', 'Unsupported zero cell or invalid count',
    'Only RR supported', 'Dataset directory missing', 'Limit must be 1..100',
    'Invalid discovery snapshot', 'Invalid owner config', 'Invalid per-paper budget',
    'Batch case directory missing', 'Missing queue directory',
})
FAILURE_HINTS = {
    'workspace': 'Choose a new private directory outside Git',
    'status': 'Check the local workspace, cutoff and batch selection',
    'reproduce': 'Check the analysis JSON and supported method',
    'discover': 'Check Europe PMC access and the private workspace',
    'screen': 'Check local dataset files and output path',
    'prepare': 'Check the 20 human-adjudicated records and batch path',
    'score': 'Check the frozen batch and trial predictions',
    'stage': 'Check the selected case and handoff directory',
    'challenge': 'Check both isolated results and the frozen manifest',
    'assess': 'Check isolated skeptic evidence and comparison',
    'impact': 'Check the frozen comparison and skeptic assessment',
}


def report_failure(kind, error, mode, stream=None):
    """Report a concise error without exposing arbitrary exception messages."""
    if isinstance(error, FileExistsError):
        reason, hint = 'Output already exists', 'Keep existing evidence; review the chosen output path'
    elif isinstance(error, FileNotFoundError):
        reason, hint = 'Required local file or directory missing', FAILURE_HINTS[kind]
    elif isinstance(error, PermissionError):
        reason, hint = 'Local access denied', 'Check private workspace permissions'
    elif isinstance(error, (json.JSONDecodeError, UnicodeError)):
        reason, hint = 'Invalid local JSON or text encoding', FAILURE_HINTS[kind]
    elif str(error) in KNOWN_REASONS:
        reason, hint = str(error), FAILURE_HINTS[kind]
        if reason == 'Stop: source instructions or missing attestation':
            hint = 'Stop; record privately and request owner review'
        elif reason in ('Owner must attest actual context isolation', 'Owner must attest actual skeptic isolation'):
            hint = 'Confirm genuine isolation with the owner before proceeding'
        elif reason in ('Batch already exists; never overwrite', 'Discovery snapshot already exists; do not overwrite'):
            hint = 'Keep existing evidence; review the chosen output path'
        elif reason.startswith('Europe PMC') or reason.endswith('from Europe PMC'):
            hint = 'Check Europe PMC access; do not substitute the query'
    elif kind == 'discover' and isinstance(error, RuntimeError):
        reason, hint = 'Europe PMC request failed', 'Check API access; do not substitute the query'
    elif isinstance(error, OSError):
        reason, hint = 'Local file operation failed', FAILURE_HINTS[kind]
    else:
        reason, hint = 'Input or evidence validation failed', FAILURE_HINTS[kind]
    emit('failure', {'reason': reason, 'next_action': hint}, mode,
         stream=sys.stderr if stream is None else stream)


def run_cli(kind, mode, action):
    """Preserve legacy output and exit status unless a human view is selected."""
    if mode not in ('compact', 'plain'):
        return action()
    try:
        return action()
    except EXPECTED_CLI_ERRORS as error:
        report_failure(kind, error, mode)
        return 1
