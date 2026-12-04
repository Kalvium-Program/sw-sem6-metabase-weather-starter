"""Prepare one local classroom dashboard. Run only against this lab's loopback URL."""
import argparse
import getpass
import json
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

BASE = 'http://127.0.0.1:3030'
SESSION = None

def api(path, body=None, method=None):
    headers = {'Content-Type': 'application/json'}
    if SESSION:
        headers['X-Metabase-Session'] = SESSION
    req = Request(BASE + '/api/' + path, json.dumps(body).encode() if body is not None else None, headers, method=method)
    try:
        with urlopen(req, timeout=60) as resp:
            return json.load(resp)
    except HTTPError as err:
        raise SystemExit(f'Metabase {path}: HTTP {err.code}: {err.read().decode()}') from None
    except URLError:
        raise SystemExit('Metabase is not ready. Check http://localhost:3030 and wait for setup.') from None


def question(db, title, sql, display='table', description=None):
    return api('card', {'name': title, 'description': description, 'display': display, 'visualization_settings': {},
                        'dataset_query': {'database': db, 'type': 'native', 'native': {'query': sql}}})['id']


def main():
    global SESSION
    p = argparse.ArgumentParser()
    p.add_argument('--db-host', default='db')
    p.add_argument('--db-port', type=int, default=5432)
    p.add_argument('--db-name', default='metabase_lab')
    p.add_argument('--email', default='learner@example.test')
    args = p.parse_args()
    title = json.loads(Path(__file__).with_name('lab.json').read_text())['title']
    password = getpass.getpass('Local Metabase admin password: ')
    props = api('session/properties')
    if not props.get('has-user-setup') and props.get('setup-token'):
        SESSION = api('setup', {'token': props['setup-token'], 'prefs': {'site_name': 'Dashboard Lab', 'site_locale': 'en', 'allow_tracking': False},
                 'user': {'first_name': 'Dashboard', 'last_name': 'Learner', 'email': args.email, 'password': password}})['id']
    else:
        SESSION = api('session', {'username': args.email, 'password': password})['id']
    existing = next((d for d in api('dashboard') if d['name'] == title), None)
    if existing:
        print(f'{title} already exists. Open {BASE}/dashboard/{existing["id"]}; no changes made.')
        return
    details = {'host': args.db_host, 'port': args.db_port, 'dbname': args.db_name, 'user': 'dashboard_reader',
               'password': 'dashboard_lab_read', 'ssl': False, 'schema-filters-type': 'inclusion', 'schema-filters-patterns': 'reporting'}
    databases = api('database')['data']
    db = next((d['id'] for d in databases if d['name'] == title), None)
    if db is None:
        db = api('database', {'name': title, 'engine': 'postgres', 'details': details, 'is_full_sync': False})['id']
    daily = question(db, 'Daily recorded rides', 'SELECT report_date, rides FROM reporting.daily_rides ORDER BY report_date', 'bar',
                     'Only dates with verified complete trip coverage. Gaps are not zeros.')
    coverage = question(db, 'Coverage and last publication', '''SELECT concat(window_start, ' to ', window_end) AS "Window",
    requested_days AS "Requested dates", eligible_days AS "Eligible dates", wet_days AS "Wet", dry_days AS "Dry",
    excluded_partial AS "Partial trips", excluded_trace AS "Trace", excluded_light AS "Light", excluded_unknown AS "Unknown",
    last_publication_utc AS "Published (UTC)"
FROM reporting.report_status''')
    dash = api('dashboard', {'name': title, 'description': 'Synthetic teaching snapshot. Add the wet versus dry comparison after checking its denominator.'})['id']
    api(f'dashboard/{dash}', {'dashcards': [
        {'id': -1, 'card_id': daily, 'row': 0, 'col': 0, 'size_x': 24, 'size_y': 6, 'parameter_mappings': [], 'visualization_settings': {}},
        {'id': -2, 'card_id': coverage, 'row': 6, 'col': 0, 'size_x': 24, 'size_y': 4, 'parameter_mappings': [], 'visualization_settings': {}}
    ]}, method='PUT')
    print(f'Open {BASE}/dashboard/{dash} and sign in as {args.email}.')


if __name__ == '__main__':
    main()
