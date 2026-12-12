"""Metadata-only Europe PMC candidate discovery; no eligibility claims."""
import argparse
from datetime import date, datetime, timezone
import json
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from .workspace import private_root, location, write_new
from .presentation import add_view, emit

API = 'https://www.ebi.ac.uk/europepmc/webservices/rest/search'


def query(cutoff):
    d = date.fromisoformat(cutoff)
    if not date(2020, 1, 1) <= d <= datetime.now(timezone.utc).date():
        raise ValueError('Cutoff must be between 2020-01-01 and today')
    return ('SRC:MED AND IN_PMC:y AND OPEN_ACCESS:y AND '
            f'FIRST_PDATE:[2020-01-01 TO {d.isoformat()}] AND '
            '(TITLE:"meta-analysis" OR TITLE:"meta analysis") AND '
            '(ABSTRACT:randomized OR ABSTRACT:randomised)')


def fetch(params):
    request = Request(API + '?' + urlencode(params), headers={
        'Accept': 'application/json', 'User-Agent': 'RerunResearch/0.2'})
    with urlopen(request, timeout=30) as response:
        raw = response.read(4_000_001)
    if len(raw) > 4_000_000:
        raise ValueError('API response too large')
    return json.loads(raw)


def discover(cutoff, limit, get=fetch, delay=time.sleep):
    if type(limit) is not int or not 1 <= limit <= 200:
        raise ValueError('Candidate limit must be 1..200')
    q = query(cutoff)
    cursor = '*'
    seen = set()
    records = []
    page_count = 0
    for _ in range(10):
        page = get({'query': q, 'format': 'json', 'resultType': 'lite',
                    'pageSize': min(100, limit), 'cursorMark': cursor,
                    'sort': 'P_PDATE_D asc', 'synonym': 'false'})
        page_count += 1
        for row in page['resultList']['result']:
            pmcid = row.get('pmcid', '')
            if not (pmcid.startswith('PMC') and pmcid[3:].isdigit() and row.get('isOpenAccess') == 'Y'):
                continue
            doi = (row.get('doi') or '').strip().lower()
            keys = {pmcid, doi} - {''}
            if seen & keys:
                continue
            seen.update(keys)
            records.append({'pmcid': pmcid, 'doi': doi or None, 'pmid': row.get('pmid'),
                            'year': row.get('pubYear'), 'screening': 'pending'})
            if len(records) == limit:
                break
        nxt = page.get('nextCursorMark')
        if len(records) == limit or not nxt or nxt == cursor or not page['resultList']['result']:
            break
        cursor = nxt
        delay(0.5)
    return {'query': q, 'cutoff': cutoff, 'sort': 'P_PDATE_D asc',
            'retrieved_at': datetime.now(timezone.utc).isoformat(),
            'pages': page_count, 'requested': limit, 'candidates': records,
            'note': 'Frozen API order, not eligible papers. Screen by protocol; never select on suspected errors.'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workspace', required=True)
    p.add_argument('--cutoff', required=True)
    p.add_argument('--limit', type=int, required=True)
    add_view(p, default=None)
    args = p.parse_args()
    root = private_root(args.workspace)
    target = location(root, 'queue/discovery-' + date.fromisoformat(args.cutoff).isoformat() + '.json')
    if target.exists():
        raise SystemExit('Discovery snapshot already exists; do not overwrite')
    result = discover(args.cutoff, args.limit)
    write_new(target, result)
    if args.format is None:
        print(f"Saved {len(result['candidates'])} unscreened candidates locally.")
    else:
        emit('discover', result, args.format)


if __name__ == '__main__':
    main()
