import sqlite3
from pathlib import Path
DB = Path(__file__).resolve().parents[1] / 'db.sqlite3'
print('DB:', DB)
conn = sqlite3.connect(str(DB))
cur = conn.cursor()

print('\nCourses:')
try:
    cur.execute('SELECT id, name, aula, description, instructor FROM user_management_course')
    rows = cur.fetchall()
    print('count:', len(rows))
    for r in rows:
        print(r)
except Exception as e:
    print('Error reading user_management_course:', e)

print('\nSessions:')
try:
    cur.execute('SELECT id, course_id, name, start_time, end_time FROM user_management_session')
    srows = cur.fetchall()
    print('count:', len(srows))
    for s in srows:
        print(s)
except Exception as e:
    print('Error reading user_management_session:', e)

conn.close()
