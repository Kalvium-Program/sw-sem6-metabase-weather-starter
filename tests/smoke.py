"""Smoke-check the synthetic Compose lab from the local Metabase API."""
import json
from urllib.request import Request, urlopen
from pathlib import Path

BASE = 'http://127.0.0.1:3030/api/'
SESSION = None

def request(path, body=None):
    headers = {'Content-Type': 'application/json'}
    if SESSION:
        headers['X-Metabase-Session'] = SESSION
    with urlopen(Request(BASE + path, json.dumps(body).encode() if body is not None else None, headers), timeout=60) as resp:
        return json.load(resp)

def rows(card_id):
    run = request(f'card/{card_id}/query', {})
    assert run['status'] == 'completed', run['status']
    return run['data']['rows']

def main():
    global SESSION
    title = json.loads(Path('lab.json').read_text())['title']
    SESSION = request('session', {'username': 'learner@example.test', 'password': 'Synthetic-lab-123!'})['id']
    dashboard = next(d for d in request('dashboard') if d['name'] == title)
    cards = {c['card']['name']: c['card_id'] for c in request(f'dashboard/{dashboard["id"]}')['dashcards']}
    assert set(cards) == {'Daily recorded rides', 'Coverage and last publication'}, cards
    db = next(d for d in request('database')['data'] if d['name'] == title)
    assert db['details']['user'] == 'dashboard_reader'
    assert all(t['schema'] == 'reporting' for t in request(f'database/{db["id"]}/metadata')['tables'])
    status = rows(cards['Coverage and last publication'])
    weekday = title == 'Weekday Staffing Review'
    expected_status = ['2026-03-02 to 2026-03-06', 5, 4, 2, 2, 0, 0, 1, 0, '2026-03-07 16:00 UTC'] if weekday else ['2026-03-07 to 2026-03-28', 7, 5, 3, 2, 1, 0, 0, 1, '2026-03-30 15:00 UTC']
    assert status == [expected_status], status
    daily = rows(cards['Daily recorded rides'])
    assert [r[1] for r in daily] == ([40, 80, 100, 80, 150] if weekday else [0, 60, 80, 100, 80, 110]), daily
    print(f'{title}: reporting connection, seeded cards and published status verified.')

if __name__ == '__main__':
    main()
