import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE','asistencia_inteligente.settings')
import django
django.setup()
from user_management.infrastructure.repositories import DjangoCourseRepository, DjangoSessionRepository
from user_management.application.use_cases import CourseUseCases, SessionUseCases

course_cases = CourseUseCases(DjangoCourseRepository())
session_cases = SessionUseCases(DjangoSessionRepository())

courses = course_cases.get_all_courses()
print('courses_count', len(courses))
print([(getattr(c,'id'),getattr(c,'name'),getattr(c,'aula')) for c in courses])

rows = []
for course in courses:
    sessions = session_cases.get_sessions_by_course(str(getattr(course,'id','')))
    if sessions:
        for s in sessions:
            start = getattr(s,'start_time', None)
            end = getattr(s,'end_time', None)
            horario = ''
            if start and end:
                try:
                    horario = f"{start.strftime('%H:%M')} - {end.strftime('%H:%M')}"
                except Exception:
                    horario = ''
            rows.append({'course_id':getattr(course,'id',''),'name':getattr(course,'name',''),'aula':getattr(course,'aula',''),'session':getattr(s,'name',''),'professor':getattr(course,'instructor',''),'horario':horario})
    else:
        rows.append({'course_id':getattr(course,'id',''),'name':getattr(course,'name',''),'aula':getattr(course,'aula',''),'session':'','professor':getattr(course,'instructor',''),'horario':''})

print('rows_count', len(rows))
for r in rows:
    print(r)
