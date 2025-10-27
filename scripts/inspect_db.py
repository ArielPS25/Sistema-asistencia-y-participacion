import sqlite3
from pathlib import Path
DB = Path(__file__).resolve().parents[1] / 'db.sqlite3'
print('DB path:', DB)
conn = sqlite3.connect(str(DB))
cur = conn.cursor()

print('\nPRAGMA table_info("user_management_course")')
cur.execute("PRAGMA table_info('user_management_course');")
cols = cur.fetchall()
if not cols:
    print('Table user_management_course not found or has no columns')
else:
    print('columns (cid, name, type, notnull, dflt_value, pk):')
    for c in cols:
        print(c)
    names = [c[1] for c in cols]
    print('\nHas aula column?:', 'aula' in names)
    print("Has code column?:", 'code' in names)

print('\nDjango migrations for app user_management:')
try:
    cur.execute("SELECT id, app, name FROM django_migrations WHERE app='user_management' ORDER BY id;")
    migs = cur.fetchall()
    if not migs:
        print('No migrations recorded for app user_management')
    else:
        for m in migs:
            print(m)
except Exception as e:
    print('Error reading django_migrations table:', e)

conn.close()
