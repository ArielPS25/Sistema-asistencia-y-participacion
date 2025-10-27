"""
Configuración del Django Admin para User Management
"""
from django.contrib import admin
from .models import Student, Course, Session


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    """Configuración del admin para Student"""
    list_display = ('student_id', 'full_name', 'email', 'course', 'created_at')
    list_filter = ('course', 'created_at')  # is_active eliminado
    search_fields = ('student_id', 'first_name', 'last_name', 'email')
    readonly_fields = ('id', 'created_at', 'updated_at', 'facial_encoding')
    fieldsets = (
        ('Información Personal', {
            'fields': ('student_id', 'first_name', 'last_name', 'email')
        }),
        ('Información Académica', {
            'fields': ('course',)
        }),
        ('Datos Biométricos', {
            'fields': ('facial_encoding',),
            'classes': ('collapse',)
        }),
        ('Metadatos', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )

    def full_name(self, obj):
        return obj.full_name
    full_name.short_description = 'Nombre Completo'


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    """Configuración del admin para Course"""
    list_display = ('aula', 'name', 'instructor', 'created_at')  # sin is_active
    list_filter = ('instructor', 'created_at')  # sin is_active
    search_fields = ('aula', 'name', 'instructor')
    readonly_fields = ('id', 'created_at', 'updated_at')
    fieldsets = (
        ('Información del Curso', {
            'fields': ('name', 'aula', 'description', 'instructor')
        }),
        ('Metadatos', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )


@admin.register(Session)
class SessionAdmin(admin.ModelAdmin):
    """Configuración del admin para Session"""
    list_display = ('name', 'course', 'start_time', 'end_time', 'duration_display')
    list_filter = ('course', 'created_at')  # sin is_active
    search_fields = ('name', 'course__name', 'course__aula')
    readonly_fields = ('id', 'created_at', 'updated_at', 'duration_display')
    fieldsets = (
        ('Información de la Sesión', {
            'fields': ('name', 'course')
        }),
        ('Control de Tiempo', {
            'fields': ('start_time', 'end_time', 'duration_display')
        }),
        ('Metadatos', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )

    def duration_display(self, obj):
        duration = obj.duration_minutes
        if duration:
            return f"{duration} minutos"
        return "No calculado"
    duration_display.short_description = 'Duración'

    actions = ['start_selected_sessions', 'end_selected_sessions']

    def start_selected_sessions(self, request, queryset):
        """Acción para iniciar sesiones seleccionadas"""
        from django.utils import timezone

        # Si solo manejas una sesión, podrías eliminar esta validación,
        # pero la dejamos para mantener el control
        if queryset.count() > 1:
            self.message_user(request, "Solo puede iniciar una sesión a la vez.", level='ERROR')
            return

        session = queryset.first()
        session.start_time = timezone.now()
        session.save()

        self.message_user(request, f"Sesión '{session.name}' iniciada correctamente.")

    start_selected_sessions.short_description = "Iniciar sesiones seleccionadas"

    def end_selected_sessions(self, request, queryset):
        """Acción para finalizar sesiones seleccionadas"""
        from django.utils import timezone

        updated = 0
        for session in queryset:
            session.end_time = timezone.now()
            session.save()
            updated += 1

        self.message_user(request, f"{updated} sesión(es) finalizada(s) correctamente.")

    end_selected_sessions.short_description = "Finalizar sesiones seleccionadas"


# Personalización del sitio de administración
admin.site.site_header = "Sistema de Asistencia Inteligente"
admin.site.site_title = "Administración SAI"
admin.site.index_title = "Panel de Administración"
