"""
Modelos Django para Monitoring - Infrastructure Layer
Implementa las entidades del dominio usando Django ORM
"""
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
import uuid


class FacialRecognition(models.Model):
    """Modelo Django para FacialRecognition"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student_id = models.CharField(max_length=20, verbose_name="ID Estudiante")
    session_id = models.UUIDField(verbose_name="ID Sesión")
    confidence = models.FloatField(
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        verbose_name="Confianza"
    )
    detected_at = models.DateTimeField(auto_now_add=True, verbose_name="Detectado en")
    image_path = models.CharField(max_length=500, null=True, blank=True, verbose_name="Ruta de Imagen")
    # Nuevo campo opcional para almacenar la imagen subida asociada al reconocimiento
    image = models.ImageField(upload_to='monitoring/facial_images/', null=True, blank=True, verbose_name="Imagen")
    
    class Meta:
        verbose_name = "Reconocimiento Facial"
        verbose_name_plural = "Reconocimientos Faciales"
        ordering = ['-detected_at']
        indexes = [
            models.Index(fields=['session_id', 'detected_at']),
            models.Index(fields=['student_id', 'session_id']),
        ]
    
    def __str__(self):
        return f"Reconocimiento {self.student_id} - {self.confidence:.2f}"


class Attendance(models.Model):
    """Modelo Django para Attendance"""
    
    class AttendanceStatus(models.TextChoices):
        PRESENT = 'present', 'Presente'
        ABSENT = 'absent', 'Ausente'
        LATE = 'late', 'Tardío'
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student_id = models.CharField(max_length=20, verbose_name="ID Estudiante")
    session_id = models.UUIDField(verbose_name="ID Sesión")
    entry_time = models.DateTimeField(null=True, blank=True, verbose_name="Hora de Entrada")
    exit_time = models.DateTimeField(null=True, blank=True, verbose_name="Hora de Salida")
    status = models.CharField(
        max_length=10,
        choices=AttendanceStatus.choices,
        default=AttendanceStatus.ABSENT,
        verbose_name="Estado"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Fecha de Actualización")
    
    class Meta:
        verbose_name = "Asistencia"
        verbose_name_plural = "Asistencias"
        ordering = ['-created_at']
        unique_together = ['student_id', 'session_id']
        indexes = [
            models.Index(fields=['session_id', 'status']),
            models.Index(fields=['student_id']),
        ]
    
    def __str__(self):
        return f"Asistencia {self.student_id} - {self.get_status_display()}"
    
    @property
    def duration_minutes(self):
        """Retorna la duración de permanencia en minutos"""
        if self.entry_time and self.exit_time:
            delta = self.exit_time - self.entry_time
            return int(delta.total_seconds() / 60)
        return None
    
    @property
    def is_present(self):
        """Verifica si el estudiante está presente"""
        return self.status in [self.AttendanceStatus.PRESENT, self.AttendanceStatus.LATE]


class Participation(models.Model):
    """Modelo Django para Participation"""
    
    class ParticipationType(models.TextChoices):
        HAND_RAISED = 'hand_raised', 'Mano Levantada'
        VERBAL = 'verbal', 'Verbal'
        COMBINED = 'combined', 'Combinado'
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student_id = models.CharField(max_length=20, verbose_name="ID Estudiante")
    session_id = models.UUIDField(verbose_name="ID Sesión")
    participation_type = models.CharField(
        max_length=15,
        choices=ParticipationType.choices,
        default=ParticipationType.HAND_RAISED,
        verbose_name="Tipo de Participación"
    )
    detected_at = models.DateTimeField(auto_now_add=True, verbose_name="Detectado en")
    confidence = models.FloatField(
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        default=1.0,
        verbose_name="Confianza"
    )
    points_awarded = models.IntegerField(default=1, verbose_name="Puntos Otorgados")
    is_valid = models.BooleanField(default=True, verbose_name="Es Válida")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")
    
    class Meta:
        verbose_name = "Participación"
        verbose_name_plural = "Participaciones"
        ordering = ['-detected_at']
        indexes = [
            models.Index(fields=['session_id', 'detected_at']),
            models.Index(fields=['student_id', 'session_id']),
            models.Index(fields=['is_valid']),
        ]
    
    def __str__(self):
        return f"Participación {self.student_id} - {self.get_participation_type_display()}"


class DetectionEvent(models.Model):
    """Modelo Django para DetectionEvent"""
    
    class EventType(models.TextChoices):
        FACE_DETECTION = 'face_detection', 'Detección Facial'
        HAND_DETECTION = 'hand_detection', 'Detección de Mano'
        MOUTH_MOVEMENT = 'mouth_movement', 'Movimiento de Boca'
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session_id = models.UUIDField(verbose_name="ID Sesión")
    event_type = models.CharField(
        max_length=20,
        choices=EventType.choices,
        verbose_name="Tipo de Evento"
    )
    student_id = models.CharField(max_length=20, null=True, blank=True, verbose_name="ID Estudiante")
    confidence = models.FloatField(
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        default=0.0,
        verbose_name="Confianza"
    )
    coordinates = models.JSONField(null=True, blank=True, verbose_name="Coordenadas")
    timestamp = models.DateTimeField(auto_now_add=True, verbose_name="Marca de Tiempo")
    processed = models.BooleanField(default=False, verbose_name="Procesado")
    
    class Meta:
        verbose_name = "Evento de Detección"
        verbose_name_plural = "Eventos de Detección"
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['session_id', 'processed']),
            models.Index(fields=['event_type', 'timestamp']),
            models.Index(fields=['student_id']),
        ]
    
    def __str__(self):
        return f"Evento {self.get_event_type_display()} - {self.timestamp}"


class SessionMonitoring(models.Model):
    """Modelo Django para SessionMonitoring"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session_id = models.UUIDField(unique=True, verbose_name="ID Sesión")
    total_detections = models.IntegerField(default=0, verbose_name="Total Detecciones")
    total_participations = models.IntegerField(default=0, verbose_name="Total Participaciones")
    active_students = models.IntegerField(default=0, verbose_name="Estudiantes Activos")
    start_monitoring = models.DateTimeField(null=True, blank=True, verbose_name="Inicio Monitoreo")
    end_monitoring = models.DateTimeField(null=True, blank=True, verbose_name="Fin Monitoreo")
    # 'is_active' removed intentionally; infer active state from start_monitoring/end_monitoring
    
    class Meta:
        verbose_name = "Monitoreo de Sesión"
        verbose_name_plural = "Monitoreos de Sesión"
        ordering = ['-start_monitoring']
        indexes = [
            models.Index(fields=['session_id']),
        ]
    
    def __str__(self):
        return f"Monitoreo Sesión {self.session_id}"
    
    @property
    def monitoring_duration_minutes(self):
        """Retorna la duración del monitoreo en minutos"""
        if self.start_monitoring and self.end_monitoring:
            delta = self.end_monitoring - self.start_monitoring
            return int(delta.total_seconds() / 60)
        return None


class ModuleOption(models.Model):
    """Modelo para almacenar las 3 opciones del Módulo 3 con su imagen"""
    KEY_CHOICES = [
        ('user_management', 'Gestión de usuarios'),
        ('analytics', 'Reportes y estadísticas'),
        ('monitoring', 'Monitoreo en tiempo real'),
    ]

    id = models.BigAutoField(primary_key=True)
    key = models.CharField(max_length=50, choices=KEY_CHOICES, unique=True, verbose_name='Clave')
    label = models.CharField(max_length=100, verbose_name='Etiqueta')
    image = models.ImageField(upload_to='module_options/', null=True, blank=True, verbose_name='Imagen')

    class Meta:
        verbose_name = 'Opción Módulo'
        verbose_name_plural = 'Opciones Módulo'

    def __str__(self):
        return f"{self.get_key_display()} - {self.label}"
