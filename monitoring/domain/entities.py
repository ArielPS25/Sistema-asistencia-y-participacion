"""
Entidades del dominio para Monitoring
Contiene la lógica de negocio pura para detección facial, asistencia y participación
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List
import uuid
from enum import Enum


class AttendanceStatus(Enum):
    """Estados de asistencia"""
    PRESENT = "present"
    ABSENT = "absent"
    LATE = "late"


class ParticipationType(Enum):
    """Tipos de participación"""
    HAND_RAISED = "hand_raised"
    VERBAL = "verbal"
    COMBINED = "combined"


@dataclass
class FacialRecognition:
    """Entidad para reconocimiento facial"""
    id: Optional[str] = None
    student_id: str = ""
    confidence: float = 0.0
    detected_at: Optional[datetime] = None
    image_path: Optional[str] = None
    session_id: str = ""
    
    def __post_init__(self):
        if self.id is None:
            self.id = str(uuid.uuid4())
        if self.detected_at is None:
            self.detected_at = datetime.now()
    
    def is_confident_match(self, threshold: float = 0.8) -> bool:
        """Verifica si la confianza supera el umbral"""
        return self.confidence >= threshold


@dataclass
class Attendance:
    """Entidad para registro de asistencia"""
    id: Optional[str] = None
    student_id: str = ""
    session_id: str = ""
    entry_time: Optional[datetime] = None
    exit_time: Optional[datetime] = None
    status: AttendanceStatus = AttendanceStatus.ABSENT
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def __post_init__(self):
        if self.id is None:
            self.id = str(uuid.uuid4())
        if self.created_at is None:
            self.created_at = datetime.now()
        self.updated_at = datetime.now()
    
    def mark_entry(self) -> None:
        """Marca la entrada del estudiante"""
        self.entry_time = datetime.now()
        self.status = AttendanceStatus.PRESENT
        self.updated_at = datetime.now()
    
    def mark_exit(self) -> None:
        """Marca la salida del estudiante"""
        self.exit_time = datetime.now()
        self.updated_at = datetime.now()
    
    def mark_late(self) -> None:
        """Marca al estudiante como tardío"""
        self.entry_time = datetime.now()
        self.status = AttendanceStatus.LATE
        self.updated_at = datetime.now()
    
    @property
    def duration_minutes(self) -> Optional[int]:
        """Retorna la duración de permanencia en minutos"""
        if self.entry_time and self.exit_time:
            delta = self.exit_time - self.entry_time
            return int(delta.total_seconds() / 60)
        return None
    
    @property
    def is_present(self) -> bool:
        """Verifica si el estudiante está presente"""
        return self.status in [AttendanceStatus.PRESENT, AttendanceStatus.LATE]


@dataclass
class Participation:
    """Entidad para registro de participación"""
    id: Optional[str] = None
    student_id: str = ""
    session_id: str = ""
    participation_type: ParticipationType = ParticipationType.HAND_RAISED
    detected_at: Optional[datetime] = None
    confidence: float = 0.0
    points_awarded: int = 1
    is_valid: bool = True
    created_at: Optional[datetime] = None
    
    def __post_init__(self):
        if self.id is None:
            self.id = str(uuid.uuid4())
        if self.detected_at is None:
            self.detected_at = datetime.now()
        if self.created_at is None:
            self.created_at = datetime.now()
    
    def validate_participation(self, min_confidence: float = 0.7) -> bool:
        """Valida la participación basada en la confianza"""
        self.is_valid = self.confidence >= min_confidence
        return self.is_valid
    
    def award_points(self, points: int = 1) -> None:
        """Asigna puntos por la participación"""
        if self.is_valid:
            self.points_awarded = points
        else:
            self.points_awarded = 0


@dataclass
class DetectionEvent:
    """Entidad para eventos de detección en tiempo real"""
    id: Optional[str] = None
    session_id: str = ""
    event_type: str = ""  # 'face_detection', 'hand_detection', 'mouth_movement'
    student_id: Optional[str] = None
    confidence: float = 0.0
    coordinates: Optional[dict] = None  # Coordenadas de detección
    timestamp: Optional[datetime] = None
    processed: bool = False
    
    def __post_init__(self):
        if self.id is None:
            self.id = str(uuid.uuid4())
        if self.timestamp is None:
            self.timestamp = datetime.now()
    
    def mark_processed(self) -> None:
        """Marca el evento como procesado"""
        self.processed = True
    
    def is_face_detection(self) -> bool:
        """Verifica si es un evento de detección facial"""
        return self.event_type == 'face_detection'
    
    def is_participation_event(self) -> bool:
        """Verifica si es un evento de participación"""
        return self.event_type in ['hand_detection', 'mouth_movement']


@dataclass
class SessionMonitoring:
    """Entidad para monitoreo de sesión"""
    id: Optional[str] = None
    session_id: str = ""
    total_detections: int = 0
    total_participations: int = 0
    active_students: int = 0
    start_monitoring: Optional[datetime] = None
    end_monitoring: Optional[datetime] = None
    # is_active removed; infer state from start_monitoring/end_monitoring
    
    def __post_init__(self):
        if self.id is None:
            self.id = str(uuid.uuid4())
    
    def start_session_monitoring(self) -> None:
        """Inicia el monitoreo de la sesión"""
        self.start_monitoring = datetime.now()
        # active state inferred from timestamps
    
    def end_session_monitoring(self) -> None:
        """Finaliza el monitoreo de la sesión"""
        self.end_monitoring = datetime.now()
        # active state inferred from timestamps
    
    def increment_detections(self) -> None:
        """Incrementa el contador de detecciones"""
        self.total_detections += 1
    
    def increment_participations(self) -> None:
        """Incrementa el contador de participaciones"""
        self.total_participations += 1
    
    def update_active_students(self, count: int) -> None:
        """Actualiza el número de estudiantes activos"""
        self.active_students = count
    
    @property
    def monitoring_duration_minutes(self) -> Optional[int]:
        """Retorna la duración del monitoreo en minutos"""
        if self.start_monitoring and self.end_monitoring:
            delta = self.end_monitoring - self.start_monitoring
            return int(delta.total_seconds() / 60)
        return None
