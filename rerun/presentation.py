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

    def rr(label, values):
        line('data', label, f"RR {values['rr']:.8g} | CI {values['lower']:.8g} to {values['upper']:.8g}")

    status = result.get('status')
    if kind == 'guide':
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
            line('wait', 'Calculation only - not a verified finding')
        else:
            line('stop', 'Baseline not reproduced', result.get('reason', status))
            if 'calculated' in result:
                rr('Calculated', result['calculated'])
            line('wait', 'No verification')
    elif kind == 'discover':
        line('data', 'Candidates saved', ratio(len(result['candidates']), result['requested']))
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
        for key, label in (('candidate', 'Candidate'), ('machine_verified', 'Machine-verified labels')):
            metrics = result[key]
            line('data', label + ' recall', f"{ratio(metrics['exact_cell_hits'], metrics['target_cells'])} ({rate(metrics['recall'])})")
            line('data', label + ' clean flags (checked)', f"{ratio(metrics['clean_flagged_trials'], result['clean_checked'])} ({rate(metrics['clean_rate_checked'])})")
            line('data', label + ' wrong/non-target flags', metrics['wrong_or_non_target_flags'])
        line('data', 'Complete eligible hits', ratio(result['eligible_complete_hits'], result['eligible_complete_findings']))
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
