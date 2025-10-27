"""
Interfaces de repositorios para Monitoring
Define contratos que deben implementar las capas de infraestructura
"""
from abc import ABC, abstractmethod
from typing import List, Optional
from datetime import datetime
from .entities import (
    FacialRecognition, Attendance, Participation, 
    DetectionEvent, SessionMonitoring, AttendanceStatus
)


class FacialRecognitionRepository(ABC):
    """Interface para el repositorio de reconocimiento facial"""
    
    @abstractmethod
    def save(self, recognition: FacialRecognition) -> FacialRecognition:
        """Guarda un registro de reconocimiento facial"""
        pass
    
    @abstractmethod
    def find_by_id(self, recognition_id: str) -> Optional[FacialRecognition]:
        """Busca un reconocimiento por ID"""
        pass
    
    @abstractmethod
    def find_by_session(self, session_id: str) -> List[FacialRecognition]:
        """Busca reconocimientos por sesión"""
        pass
    
    @abstractmethod
    def find_by_student_and_session(self, student_id: str, session_id: str) -> List[FacialRecognition]:
        """Busca reconocimientos por estudiante y sesión"""
        pass
    
    @abstractmethod
    def find_recent(self, minutes: int = 5) -> List[FacialRecognition]:
        """Busca reconocimientos recientes"""
        pass
    
    @abstractmethod
    def delete(self, recognition_id: str) -> bool:
        """Elimina un reconocimiento"""
        pass


class AttendanceRepository(ABC):
    """Interface para el repositorio de asistencia"""
    
    @abstractmethod
    def save(self, attendance: Attendance) -> Attendance:
        """Guarda un registro de asistencia"""
        pass
    
    @abstractmethod
    def find_by_id(self, attendance_id: str) -> Optional[Attendance]:
        """Busca una asistencia por ID"""
        pass
    
    @abstractmethod
    def find_by_student_and_session(self, student_id: str, session_id: str) -> Optional[Attendance]:
        """Busca asistencia por estudiante y sesión"""
        pass
    
    @abstractmethod
    def find_by_session(self, session_id: str) -> List[Attendance]:
        """Busca todas las asistencias de una sesión"""
        pass
    
    @abstractmethod
    def find_by_student(self, student_id: str) -> List[Attendance]:
        """Busca todas las asistencias de un estudiante"""
        pass
    
    @abstractmethod
    def find_by_status(self, session_id: str, status: AttendanceStatus) -> List[Attendance]:
        """Busca asistencias por estado en una sesión"""
        pass
    
    @abstractmethod
    def find_present_students(self, session_id: str) -> List[Attendance]:
        """Busca estudiantes presentes en una sesión"""
        pass
    
    @abstractmethod
    def delete(self, attendance_id: str) -> bool:
        """Elimina un registro de asistencia"""
        pass


class ParticipationRepository(ABC):
    """Interface para el repositorio de participación"""
    
    @abstractmethod
    def save(self, participation: Participation) -> Participation:
        """Guarda un registro de participación"""
        pass
    
    @abstractmethod
    def find_by_id(self, participation_id: str) -> Optional[Participation]:
        """Busca una participación por ID"""
        pass
    
    @abstractmethod
    def find_by_student_and_session(self, student_id: str, session_id: str) -> List[Participation]:
        """Busca participaciones por estudiante y sesión"""
        pass
    
    @abstractmethod
    def find_by_session(self, session_id: str) -> List[Participation]:
        """Busca todas las participaciones de una sesión"""
        pass
    
    @abstractmethod
    def find_by_student(self, student_id: str) -> List[Participation]:
        """Busca todas las participaciones de un estudiante"""
        pass
    
    @abstractmethod
    def find_valid_participations(self, session_id: str) -> List[Participation]:
        """Busca participaciones válidas de una sesión"""
        pass
    
    @abstractmethod
    def count_student_points(self, student_id: str, session_id: str) -> int:
        """Cuenta los puntos de un estudiante en una sesión"""
        pass
    
    @abstractmethod
    def find_recent(self, session_id: str, minutes: int = 1) -> List[Participation]:
        """Busca participaciones recientes para evitar duplicados"""
        pass
    
    @abstractmethod
    def delete(self, participation_id: str) -> bool:
        """Elimina un registro de participación"""
        pass


class DetectionEventRepository(ABC):
    """Interface para el repositorio de eventos de detección"""
    
    @abstractmethod
    def save(self, event: DetectionEvent) -> DetectionEvent:
        """Guarda un evento de detección"""
        pass
    
    @abstractmethod
    def find_by_id(self, event_id: str) -> Optional[DetectionEvent]:
        """Busca un evento por ID"""
        pass
    
    @abstractmethod
    def find_by_session(self, session_id: str) -> List[DetectionEvent]:
        """Busca eventos por sesión"""
        pass
    
    @abstractmethod
    def find_unprocessed(self, session_id: str) -> List[DetectionEvent]:
        """Busca eventos no procesados de una sesión"""
        pass
    
    @abstractmethod
    def find_by_type(self, session_id: str, event_type: str) -> List[DetectionEvent]:
        """Busca eventos por tipo"""
        pass
    
    @abstractmethod
    def find_recent(self, session_id: str, minutes: int = 5) -> List[DetectionEvent]:
        """Busca eventos recientes"""
        pass
    
    @abstractmethod
    def mark_as_processed(self, event_ids: List[str]) -> bool:
        """Marca eventos como procesados"""
        pass
    
    @abstractmethod
    def delete_old_events(self, days: int = 30) -> int:
        """Elimina eventos antiguos"""
        pass


class SessionMonitoringRepository(ABC):
    """Interface para el repositorio de monitoreo de sesiones"""
    
    @abstractmethod
    def save(self, monitoring: SessionMonitoring) -> SessionMonitoring:
        """Guarda un registro de monitoreo"""
        pass
    
    @abstractmethod
    def find_by_id(self, monitoring_id: str) -> Optional[SessionMonitoring]:
        """Busca un monitoreo por ID"""
        pass
    
    @abstractmethod
    def find_by_session(self, session_id: str) -> Optional[SessionMonitoring]:
        """Busca el monitoreo de una sesión"""
        pass
    
    @abstractmethod
    def find_active_monitoring(self) -> Optional[SessionMonitoring]:
        """Busca el monitoreo activo actual"""
        pass
    
    @abstractmethod
    def find_all(self) -> List[SessionMonitoring]:
        """Retorna todos los monitoreos"""
        pass
    
    @abstractmethod
    def delete(self, monitoring_id: str) -> bool:
        """Elimina un registro de monitoreo"""
        pass
