import io
import json
import unittest
from urllib.error import HTTPError, URLError
from rerun.discovery import discover, fetch


class _FakeResponse:
    def __init__(self, payload: bytes):
        self._buf = io.BytesIO(payload)

    def read(self, n=-1):
        return self._buf.read(n)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class DiscoveryFailClosedTest(unittest.TestCase):
    def test_fetch_retries_transient_http_and_succeeds(self):
        sleeps = []
        calls = 0

        def opener(req, timeout=30):
            nonlocal calls
            calls += 1
            if calls == 1:
                raise HTTPError(req.full_url, 429, 'Too Many Requests', {}, None)
            if calls == 2:
                raise HTTPError(req.full_url, 503, 'Service Unavailable', {}, None)
            return _FakeResponse(b'{"resultList":{"result":[]}}')

        result = fetch({'query': 'x'}, opener=opener, delay=sleeps.append, max_attempts=3)
        self.assertEqual(calls, 3)
        self.assertEqual(sleeps, [0.5, 1.0])
        self.assertEqual(result['resultList']['result'], [])

    def test_fetch_fails_closed_on_400_without_retry(self):
        calls = 0

        def opener(req, timeout=30):
            nonlocal calls
            calls += 1
            raise HTTPError(req.full_url, 400, 'Bad Request', {}, None)

        with self.assertRaises(RuntimeError):
            fetch({'query': 'x'}, opener=opener, delay=lambda _: None, max_attempts=3)
        self.assertEqual(calls, 1)

    def test_fetch_fails_closed_after_network_retries_exhausted(self):
        calls = 0

        def opener(req, timeout=30):
            nonlocal calls
            calls += 1
            raise URLError('dns failed')

        with self.assertRaises(RuntimeError):
            fetch({'query': 'x'}, opener=opener, delay=lambda _: None, max_attempts=2)
        self.assertEqual(calls, 2)

    def test_fetch_rejects_oversized_and_invalid_json(self):
        with self.assertRaises(ValueError):
            fetch({'query': 'x'}, opener=lambda req, timeout=30: _FakeResponse(b'a' * 4_000_001))
        with self.assertRaises(ValueError):
            fetch({'query': 'x'}, opener=lambda req, timeout=30: _FakeResponse(b'{bad json'))
        with self.assertRaises(ValueError):
            fetch({'query': 'x'}, opener=lambda req, timeout=30: _FakeResponse(b'[]'))

    def test_discover_fails_closed_on_malformed_second_page(self):
        pages = [
            {'resultList': {'result': [{'pmcid': 'PMC1001', 'isOpenAccess': 'Y', 'doi': '10.1/a'}]}, 'nextCursorMark': 'c2'},
            {'resultList': {'result': 'not-a-list'}, 'nextCursorMark': 'c3'},
        ]
        idx = 0

        def fake_get(params):
            nonlocal idx
            p = pages[idx]
            idx += 1
            return p

        with self.assertRaises(ValueError):
            discover('2024-01-01', 2, get=fake_get, delay=lambda _: None)

    def test_discover_preserves_order_and_deduplicates(self):
        page = {
            'resultList': {
                'result': [
                    {'pmcid': 'PMC1001', 'isOpenAccess': 'Y', 'doi': '10.1/A', 'pmid': '1', 'pubYear': '2021'},
                    {'pmcid': 'PMC1002', 'isOpenAccess': 'Y', 'doi': '10.1/a', 'pmid': '2', 'pubYear': '2021'},
                    {'pmcid': 'PMC1003', 'isOpenAccess': 'N', 'doi': '10.1/b', 'pmid': '3', 'pubYear': '2021'},
                    {'pmcid': 'PMC1004', 'isOpenAccess': 'Y', 'doi': '10.1/c', 'pmid': '4', 'pubYear': '2022'},
                ]
            },
            'nextCursorMark': '*',
        }
        out = discover('2024-01-01', 5, get=lambda _: page, delay=lambda _: None)
        self.assertEqual([c['pmcid'] for c in out['candidates']], ['PMC1001', 'PMC1004'])


if __name__ == '__main__':
    unittest.main()
