"""Diagnostic : teste les endpoints mobile via le serveur runserver.

Prerequis : le backend doit tourner (python manage.py runserver).

Usage :
    python test_endpoints_mobile.py                       # cmr0002 (Pauline)
    python test_endpoints_mobile.py cmr0003 motdepasse   # autre utilisateur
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
    except Exception as e:
        return -1, f'{type(e).__name__}: {e}'


print(f'\n=== Login {USERNAME} ...')
code, body = http('POST', f'{BASE}/api/auth/login/',
                  {'username': USERNAME, 'password': PASSWORD})
if code != 200:
    print(f'[ERREUR login] status={code}')
    print(body[:500])
    sys.exit(1)
tokens = json.loads(body)
access = tokens.get('access')
print(f'[OK] token recu')

# Recuperer employee_id via /me/
code, body = http('GET', f'{BASE}/api/auth/me/', token=access)
me = json.loads(body) if code == 200 else {}
emp_id = me.get('employee_id')
print(f'[/me/] status={code}  employee_id={emp_id}  role={me.get("role")}')

endpoints = [
    '/api/auth/me/',
    '/api/conges/',
    f'/api/conges/?employee={emp_id}' if emp_id else '/api/conges/',
    f'/api/conges/soldes/?employee={emp_id}' if emp_id else '/api/conges/soldes/',
    '/api/conges/types/',
    f'/api/missions/?employee={emp_id}' if emp_id else '/api/missions/',
    f'/api/competences/?employee={emp_id}' if emp_id else '/api/competences/',
    f'/api/competences/expirantes/?employee={emp_id}' if emp_id else '/api/competences/expirantes/',
    '/api/coulissement/propositions/',
    '/api/notifications/',
    '/api/heures/me/semaine/',
    '/api/chatbot/questions/',
]

print('\n=== Tests endpoints ===')
for url in endpoints:
    code, body = http('GET', f'{BASE}{url}', token=access)
    marker = '[OK] ' if code == 200 else '[ERR]'
    print(f'{marker} {code}  {url}')
    if code != 200:
        print(f'       body: {body[:400]}')

print('\nCopie-colle ce resultat.')
