"""Metadata-only Europe PMC candidate discovery; no eligibility claims."""
import argparse
from datetime import date, datetime, timezone
import json
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from .workspace import private_root, location, write_new
from .presentation import add_view, emit, run_cli

API = 'https://www.ebi.ac.uk/europepmc/webservices/rest/search'
TRANSIENT_HTTP_CODES = frozenset({429, 500, 502, 503, 504})


def query(cutoff):
    d = date.fromisoformat(cutoff)
    if not date(2020, 1, 1) <= d <= datetime.now(timezone.utc).date():
        raise ValueError('Cutoff must be between 2020-01-01 and today')
    return ('SRC:MED AND IN_PMC:y AND OPEN_ACCESS:y AND '
            f'FIRST_PDATE:[2020-01-01 TO {d.isoformat()}] AND '
            '(TITLE:"meta-analysis" OR TITLE:"meta analysis") AND '
            '(ABSTRACT:randomized OR ABSTRACT:randomised)')


def fetch(params, opener=urlopen, delay=time.sleep, max_attempts=3):
    if type(max_attempts) is not int or not 1 <= max_attempts <= 5:
        raise ValueError('max_attempts must be 1..5')
    request = Request(API + '?' + urlencode(params), headers={
        'Accept': 'application/json', 'User-Agent': 'RerunResearch/0.2'})
    last_error = None
    for attempt in range(1, max_attempts + 1):
        try:
            with opener(request, timeout=30) as response:
                raw = response.read(4_000_001)
            break
        except HTTPError as err:
            code = err.code
            err.close()
            if code not in TRANSIENT_HTTP_CODES or attempt == max_attempts:
                raise RuntimeError(f'Europe PMC HTTP error {code}') from err
            last_error = err
        except (URLError, TimeoutError) as err:
            if attempt == max_attempts:
                raise RuntimeError('Europe PMC network request failed') from err
            last_error = err
        delay(0.5 * (2 ** (attempt - 1)))
    else:
        raise RuntimeError('Europe PMC request exhausted retries') from last_error
    if len(raw) > 4_000_000:
        raise ValueError('API response too large')
    try:
        parsed = json.loads(raw)
    except (UnicodeDecodeError, json.JSONDecodeError) as err:
        raise ValueError('Invalid JSON from Europe PMC') from err
    if not isinstance(parsed, dict):
        raise ValueError('Malformed Europe PMC response')
    return parsed


def _hit_count(page):
    """API-reported total for the query; None when absent, error when malformed."""
    if 'hitCount' not in page:
        return None
    value = page['hitCount']
    if type(value) is not int or value < 0:
        raise ValueError('Malformed Europe PMC hitCount')
    return value


def discover(cutoff, limit, get=fetch, delay=time.sleep):
    if type(limit) is not int or not 1 <= limit <= 200:
        raise ValueError('Candidate limit must be 1..200')
    q = query(cutoff)
    cursor = '*'
    seen = set()
    records = []
    page_count = 0
    rows_scanned = 0
    hit_count = None
    skipped = {'missing_or_invalid_pmcid': 0, 'not_open_access': 0, 'duplicate': 0}
    for _ in range(10):
        page = get({'query': q, 'format': 'json', 'resultType': 'lite',
                    'pageSize': min(100, limit), 'cursorMark': cursor,
                    'sort': 'P_PDATE_D asc', 'synonym': 'false'})
        if not isinstance(page, dict) or not isinstance(page.get('resultList'), dict) or not isinstance(page['resultList'].get('result'), list):
            raise ValueError('Malformed Europe PMC response')
        if page_count == 0:
            hit_count = _hit_count(page)
        page_count += 1
        rows = page['resultList']['result']
        for row in rows:
            if not isinstance(row, dict):
                raise ValueError('Malformed Europe PMC record')
            rows_scanned += 1
            pmcid = row.get('pmcid', '')
            if not (isinstance(pmcid, str) and pmcid.startswith('PMC') and pmcid[3:].isdigit()):
                skipped['missing_or_invalid_pmcid'] += 1
                continue
            if row.get('isOpenAccess') != 'Y':
                skipped['not_open_access'] += 1
                continue
            doi = (row.get('doi') or '').strip().lower()
            keys = {pmcid, doi} - {''}
            if seen & keys:
                skipped['duplicate'] += 1
                continue
            seen.update(keys)
            records.append({'pmcid': pmcid, 'doi': doi or None, 'pmid': row.get('pmid'),
                            'year': row.get('pubYear'), 'screening': 'pending'})
            if len(records) == limit:
                break
        nxt = page.get('nextCursorMark')
        if len(records) == limit or not nxt or nxt == cursor or not rows:
            break
        cursor = nxt
        delay(0.5)
    return {'query': q, 'cutoff': cutoff, 'sort': 'P_PDATE_D asc',
            'retrieved_at': datetime.now(timezone.utc).isoformat(),
            'pages': page_count, 'requested': limit, 'hit_count': hit_count,
            'rows_scanned': rows_scanned, 'skipped': skipped, 'candidates': records,
            'note': 'Frozen API order, not eligible papers. Screen by protocol; never select on suspected errors.'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workspace', required=True)
    p.add_argument('--cutoff', required=True)
    p.add_argument('--limit', type=int, required=True)
    add_view(p, default=None)
    args = p.parse_args()
    return run_cli('discover', args.format, lambda: execute(args))


def execute(args):
    root = private_root(args.workspace)
    target = location(root, 'queue/discovery-' + date.fromisoformat(args.cutoff).isoformat() + '.json')
    if target.exists():
        if args.format in ('compact', 'plain'):
            raise ValueError('Discovery snapshot already exists; do not overwrite')
        raise SystemExit('Discovery snapshot already exists; do not overwrite')
    result = discover(args.cutoff, args.limit)
    write_new(target, result)
    if args.format is None:
        print(f"Saved {len(result['candidates'])} unscreened candidates locally.")
    else:
        emit('discover', result, args.format)


if __name__ == '__main__':
    raise SystemExit(main())
