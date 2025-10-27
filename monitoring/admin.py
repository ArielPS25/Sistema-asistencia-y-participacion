"""
Configuración del Django Admin para Monitoring
"""
from django.contrib import admin
from .models import FacialRecognition, Attendance, Participation, DetectionEvent, SessionMonitoring
from .models import ModuleOption


@admin.register(FacialRecognition)
class FacialRecognitionAdmin(admin.ModelAdmin):
    """Configuración del admin para FacialRecognition"""
    list_display = ('student_id', 'confidence', 'detected_at', 'session_id')
    list_filter = ('detected_at', 'confidence')
    search_fields = ('student_id', 'session_id')
    readonly_fields = ('id', 'detected_at')
    fieldsets = (
        ('Información de Reconocimiento', {
            'fields': ('student_id', 'session_id', 'confidence')
        }),
        ('Datos Adicionales', {
            'fields': ('image_path', 'detected_at'),
            'classes': ('collapse',)
        }),
        ('Metadatos', {
            'fields': ('id',),
            'classes': ('collapse',)
        })
    )
    
    def has_add_permission(self, request):
        """Deshabilitar creación manual"""
        return False


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    """Configuración del admin para Attendance"""
    list_display = ('student_id', 'session_id', 'status', 'entry_time', 'exit_time', 'duration_display')
    list_filter = ('status', 'created_at', 'entry_time')
    search_fields = ('student_id', 'session_id')
    readonly_fields = ('id', 'created_at', 'updated_at', 'duration_display')
    fieldsets = (
        ('Información de Asistencia', {
            'fields': ('student_id', 'session_id', 'status')
        }),
        ('Control de Tiempo', {
            'fields': ('entry_time', 'exit_time', 'duration_display')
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
    
    actions = ['mark_as_present', 'mark_as_late']
    
    def mark_as_present(self, request, queryset):
        """Marca asistencias como presente"""
        from django.utils import timezone
        
        updated = 0
        for attendance in queryset:
            attendance.status = Attendance.AttendanceStatus.PRESENT
            if not attendance.entry_time:
                attendance.entry_time = timezone.now()
            attendance.save()
            updated += 1
        
        self.message_user(request, f"{updated} asistencia(s) marcada(s) como presente.")
    
    mark_as_present.short_description = "Marcar como presente"
    
    def mark_as_late(self, request, queryset):
        """Marca asistencias como tardío"""
        from django.utils import timezone
        
        updated = 0
        for attendance in queryset:
            attendance.status = Attendance.AttendanceStatus.LATE
            if not attendance.entry_time:
                attendance.entry_time = timezone.now()
            attendance.save()
            updated += 1
        
        self.message_user(request, f"{updated} asistencia(s) marcada(s) como tardío.")
    
    mark_as_late.short_description = "Marcar como tardío"


@admin.register(Participation)
class ParticipationAdmin(admin.ModelAdmin):
    """Configuración del admin para Participation"""
    list_display = ('student_id', 'participation_type', 'points_awarded', 'is_valid', 'detected_at', 'confidence')
    list_filter = ('participation_type', 'is_valid', 'detected_at')
    search_fields = ('student_id', 'session_id')
    readonly_fields = ('id', 'detected_at', 'created_at')
    fieldsets = (
        ('Información de Participación', {
            'fields': ('student_id', 'session_id', 'participation_type')
        }),
        ('Validación y Puntos', {
            'fields': ('confidence', 'is_valid', 'points_awarded')
        }),
        ('Metadatos', {
            'fields': ('id', 'detected_at', 'created_at'),
            'classes': ('collapse',)
        })
    )
    
    actions = ['validate_participations', 'invalidate_participations']
    
    def validate_participations(self, request, queryset):
        """Valida participaciones seleccionadas"""
        updated = queryset.update(is_valid=True)
        self.message_user(request, f"{updated} participación(es) validada(s).")
    
    validate_participations.short_description = "Validar participaciones"
    
    def invalidate_participations(self, request, queryset):
        """Invalida participaciones seleccionadas"""
        updated = queryset.update(is_valid=False, points_awarded=0)
        self.message_user(request, f"{updated} participación(es) invalidada(s).")
    
    invalidate_participations.short_description = "Invalidar participaciones"


@admin.register(DetectionEvent)
class DetectionEventAdmin(admin.ModelAdmin):
    """Configuración del admin para DetectionEvent"""
    list_display = ('event_type', 'student_id', 'confidence', 'processed', 'timestamp')
    list_filter = ('event_type', 'processed', 'timestamp')
    search_fields = ('student_id', 'session_id')
    readonly_fields = ('id', 'timestamp')
    fieldsets = (
        ('Información del Evento', {
            'fields': ('session_id', 'event_type', 'student_id')
        }),
        ('Datos de Detección', {
            'fields': ('confidence', 'coordinates', 'processed')
        }),
        ('Metadatos', {
            'fields': ('id', 'timestamp'),
            'classes': ('collapse',)
        })
    )
    
    actions = ['mark_as_processed', 'mark_as_unprocessed']
    
    def mark_as_processed(self, request, queryset):
        """Marca eventos como procesados"""
        updated = queryset.update(processed=True)
        self.message_user(request, f"{updated} evento(s) marcado(s) como procesado.")
    
    mark_as_processed.short_description = "Marcar como procesado"
    
    def mark_as_unprocessed(self, request, queryset):
        """Marca eventos como no procesados"""
        updated = queryset.update(processed=False)
        self.message_user(request, f"{updated} evento(s) marcado(s) como no procesado.")
    
    mark_as_unprocessed.short_description = "Marcar como no procesado"
    
    def has_add_permission(self, request):
        """Deshabilitar creación manual"""
        return False


@admin.register(SessionMonitoring)
class SessionMonitoringAdmin(admin.ModelAdmin):
    """Configuración del admin para SessionMonitoring"""
    list_display = ('session_id', 'total_detections', 'total_participations', 
                   'active_students', 'start_monitoring', 'duration_display')
    list_filter = ('start_monitoring',)
    search_fields = ('session_id',)
    readonly_fields = ('id', 'duration_display')
    fieldsets = (
        ('Información de Monitoreo', {
            'fields': ('session_id',)
        }),
        ('Estadísticas', {
            'fields': ('total_detections', 'total_participations', 'active_students')
        }),
        ('Control de Tiempo', {
            'fields': ('start_monitoring', 'end_monitoring', 'duration_display')
        }),
        ('Metadatos', {
            'fields': ('id',),
            'classes': ('collapse',)
        })
    )
    
    def duration_display(self, obj):
        duration = obj.monitoring_duration_minutes
        if duration:
            return f"{duration} minutos"
        return "No calculado"
    duration_display.short_description = 'Duración del Monitoreo'
    
    actions = ['start_monitoring', 'end_monitoring']
    
    def start_monitoring(self, request, queryset):
        """Inicia el monitoreo de sesiones seleccionadas"""
        from django.utils import timezone
        
        # Verificar que no haya otro monitoreo activo (inferido por ventanas de tiempo)
        from datetime import datetime
        now = datetime.now()
        active_monitoring = [m for m in SessionMonitoring.objects.filter(start_monitoring__isnull=False, end_monitoring__isnull=False) if m.start_monitoring <= now <= m.end_monitoring]
        if active_monitoring:
            self.message_user(request, "Ya existe un monitoreo activo. Debe finalizar antes de iniciar otro.", level='ERROR')
            return
        
        if queryset.count() > 1:
            self.message_user(request, "Solo puede iniciar un monitoreo a la vez.", level='ERROR')
            return
        
        monitoring = queryset.first()
        monitoring.start_monitoring = timezone.now()
        monitoring.save()

        self.message_user(request, f"Monitoreo de sesión {monitoring.session_id} iniciado correctamente.")
    
    start_monitoring.short_description = "Iniciar monitoreo"
    
    def end_monitoring(self, request, queryset):
        """Finaliza el monitoreo de sesiones seleccionadas"""
        from django.utils import timezone
        
        updated = 0
        # End any monitoring in the queryset and any that are currently active by time window
        now = timezone.now()
        # End selected
        for monitoring in queryset:
            monitoring.end_monitoring = now
            monitoring.save()
            updated += 1
        # Also end inferred active monitorings
        for m in SessionMonitoring.objects.filter(start_monitoring__isnull=False, end_monitoring__isnull=False):
            if m.start_monitoring <= now <= m.end_monitoring:
                m.end_monitoring = now
                m.save()
                updated += 1
        
        self.message_user(request, f"{updated} monitoreo(s) finalizado(s) correctamente.")
    
    end_monitoring.short_description = "Finalizar monitoreo"


@admin.register(ModuleOption)
class ModuleOptionAdmin(admin.ModelAdmin):
    list_display = ('key', 'label', 'image_preview')
    readonly_fields = ('image_preview',)

    def image_preview(self, obj):
        if obj.image:
            return f"<img src='{obj.image.url}' style='max-height:60px;'/>"
        return "(sin imagen)"
    image_preview.allow_tags = True
    image_preview.short_description = 'Vista previa'
