from django.core.management.base import BaseCommand
from django.contrib.auth.models import User


class Command(BaseCommand):
    help = 'Crea un usuario superuser admin con contraseña 123 (solo para desarrollo)'

    def handle(self, *args, **options):
        if User.objects.filter(username='admin').exists():
            self.stdout.write(self.style.WARNING('El usuario admin ya existe'))
            return

        User.objects.create_superuser('admin', 'admin@example.com', '123')
        self.stdout.write(self.style.SUCCESS('Usuario admin creado con contraseña 123'))
