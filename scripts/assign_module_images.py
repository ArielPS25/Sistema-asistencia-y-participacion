import os
import sys
import django

# Asegurar que la raíz del proyecto está en sys.path
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'asistencia_inteligente.settings')
django.setup()

from monitoring.models import ModuleOption
from django.core.files import File

base = os.path.join(os.getcwd(), 'media', 'module_options')
mapping = {
    'user_management': os.path.join(base, 'manejo_usuario.png'),
    'analytics': os.path.join(base, 'analitica.png'),
    'monitoring': os.path.join(base, 'monitoreo.png'),
}

for key, path in mapping.items():
    if not os.path.exists(path):
        print(f'Archivo no encontrado para {key}: {path}')
        continue
    try:
        opt = ModuleOption.objects.get(key=key)
    except ModuleOption.DoesNotExist:
        print(f'No existe ModuleOption con key={key}')
        continue

    with open(path, 'rb') as f:
        opt.image.save(os.path.basename(path), File(f), save=True)
        print(f'Asignada {os.path.basename(path)} a {key}')

print('Asignación finalizada')
