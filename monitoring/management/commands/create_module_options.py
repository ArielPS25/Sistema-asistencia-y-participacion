from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Crea las 3 opciones por defecto para el Módulo 3 (si no existen)'

    def handle(self, *args, **options):
        from monitoring.models import ModuleOption

        defaults = [
            {'key': 'user_management', 'label': 'Gestión de usuarios'},
            {'key': 'analytics', 'label': 'Reportes y estadísticas'},
            {'key': 'monitoring', 'label': 'Monitoreo en tiempo real'},
        ]

        created = 0
        for item in defaults:
            obj, was_created = ModuleOption.objects.get_or_create(key=item['key'], defaults={'label': item['label']})
            if was_created:
                created += 1

        if created:
            self.stdout.write(self.style.SUCCESS(f'Creadas {created} opciones por defecto.'))
        else:
            self.stdout.write('Las opciones ya existen.')
