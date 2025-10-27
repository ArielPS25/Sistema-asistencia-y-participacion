import os
BASE = os.path.dirname(os.path.dirname(__file__))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'asistencia_inteligente.settings')
import django
django.setup()

from django.test import RequestFactory
from django.contrib.auth.models import AnonymousUser, User
from user_management import views

rf = RequestFactory()
request = rf.get('/courses/')
# Use an existing superuser if present, or create a dummy one (not persisted if DB write fails)
try:
    admin, created = User.objects.get_or_create(username='admin')
    if created:
        admin.set_password('123')
        admin.is_staff = True
        admin.is_superuser = True
        admin.save()
    request.user = admin
except Exception:
    request.user = AnonymousUser()

resp = views.course_list(request)

# The view returns an HttpResponse; try to access context_data or rendered content
try:
    ctx = resp.context_data
    rows = ctx.get('rows', None)
    print('rows_count:', len(rows) if rows is not None else 'no rows in context')
    if rows:
        for r in rows[:10]:
            print(r)
except Exception as e:
    print('Could not extract context_data from response:', e)
    # As fallback, render the template string and print
    try:
        content = resp.content.decode('utf-8')
        print('Rendered length:', len(content))
    except Exception as e2:
        print('Also failed to get rendered content:', e2)
