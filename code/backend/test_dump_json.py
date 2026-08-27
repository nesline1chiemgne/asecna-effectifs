"""Affiche le JSON reel du 1er item de chaque liste — pour comparer avec les
modeles Dart fromJson().
"""
import json
import sys
import urllib.request
import urllib.error

BASE = 'http://127.0.0.1:8000'
USERNAME = sys.argv[1] if len(sys.argv) > 1 else 'cmr0002'
PASSWORD = sys.argv[2] if len(sys.argv) > 2 else 'Asecna2026!'


def http(method, url, body=None, token=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header('Content-Type', 'application/json')
    if token:
        req.add_header('Authorization', f'Bearer {token}')
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, r.read().decode(errors='replace')
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(errors='replace')


code, body = http('POST', f'{BASE}/api/auth/login/',
                  {'username': USERNAME, 'password': PASSWORD})
access = json.loads(body).get('access')
code, body = http('GET', f'{BASE}/api/auth/me/', token=access)
me = json.loads(body)
emp_id = me.get('employee_id')

endpoints = {
    '/api/auth/me/': None,
    f'/api/conges/?employee={emp_id}': 'liste',
    f'/api/missions/?employee={emp_id}': 'liste',
    f'/api/competences/?employee={emp_id}': 'liste',
    '/api/coulissement/propositions/': 'liste',
    '/api/notifications/': 'liste',
    '/api/heures/me/semaine/': None,
    f'/api/conges/soldes/?employee={emp_id}': 'liste',
    '/api/conges/types/': 'liste',
    '/api/chatbot/questions/': 'liste',
}

for url, mode in endpoints.items():
    print('\n' + '='*70)
    print(f'GET {url}')
    print('='*70)
    code, body = http('GET', f'{BASE}{url}', token=access)
    if code != 200:
        print(f'STATUS {code} — {body[:300]}')
        continue
    try:
        j = json.loads(body)
    except Exception:
        print(body[:600])
        continue

    if mode == 'liste':
        items = j.get('results', j) if isinstance(j, dict) else j
        if isinstance(items, list):
            print(f'Nombre d elements : {len(items)}')
            if items:
                print('Premier item :')
                print(json.dumps(items[0], indent=2, ensure_ascii=False)[:2000])
            else:
                print('(liste vide)')
        else:
            print(json.dumps(j, indent=2, ensure_ascii=False)[:2000])
    else:
        print(json.dumps(j, indent=2, ensure_ascii=False)[:2000])
