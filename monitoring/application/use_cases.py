"""
Casos de uso para Monitoring
Contiene la lógica de aplicación para detección facial, asistencia y participación
"""
from typing import List, Optional
from datetime import datetime, timedelta
from ..domain.entities import (
    FacialRecognition, Attendance, Participation, DetectionEvent,
    SessionMonitoring, AttendanceStatus, ParticipationType
)
from ..domain.repositories import (
    FacialRecognitionRepository, AttendanceRepository, ParticipationRepository,
    DetectionEventRepository, SessionMonitoringRepository
)


class FacialRecognitionUseCases:
    """Casos de uso para reconocimiento facial"""

    def __init__(self, facial_recognition_repository: FacialRecognitionRepository):
        self.facial_recognition_repository = facial_recognition_repository

    def process_facial_detection(self, student_id: str, session_id: str,
                                confidence: float, image_path: Optional[str] = None) -> FacialRecognition:
        """Procesa una detección facial"""
        recognition = FacialRecognition(
            student_id=student_id,
            session_id=session_id,
            confidence=confidence,
            image_path=image_path
        )

        return self.facial_recognition_repository.save(recognition)

    def get_session_recognitions(self, session_id: str) -> List[FacialRecognition]:
        """Obtiene todos los reconocimientos de una sesión"""
        return self.facial_recognition_repository.find_by_session(session_id)

    def get_student_recognitions(self, student_id: str, session_id: str) -> List[FacialRecognition]:
        """Obtiene reconocimientos de un estudiante en una sesión"""
        return self.facial_recognition_repository.find_by_student_and_session(student_id, session_id)

    def get_recent_recognitions(self, minutes: int = 5) -> List[FacialRecognition]:
        """Obtiene reconocimientos recientes"""
        return self.facial_recognition_repository.find_recent(minutes)


class AttendanceUseCases:
    """Casos de uso para gestión de asistencia"""

    def __init__(self, attendance_repository: AttendanceRepository):
        self.attendance_repository = attendance_repository

    def mark_student_entry(self, student_id: str, session_id: str,
                          is_late: bool = False) -> Attendance:
        """Marca la entrada de un estudiante"""
        # Verificar si ya existe un registro de asistencia
        existing_attendance = self.attendance_repository.find_by_student_and_session(
            student_id, session_id
        )

        if existing_attendance:
            # Si ya existe, actualizar la entrada
            if is_late:
                existing_attendance.mark_late()
            else:
                existing_attendance.mark_entry()
            return self.attendance_repository.save(existing_attendance)

        # Crear nuevo registro de asistencia
        attendance = Attendance(
            student_id=student_id,
            session_id=session_id
        )

        if is_late:
            attendance.mark_late()
        else:
            attendance.mark_entry()

        return self.attendance_repository.save(attendance)

    def mark_student_exit(self, student_id: str, session_id: str) -> Optional[Attendance]:
        """Marca la salida de un estudiante"""
        attendance = self.attendance_repository.find_by_student_and_session(
            student_id, session_id
        )

        if not attendance:
            return None

        attendance.mark_exit()
        return self.attendance_repository.save(attendance)

    def get_session_attendance(self, session_id: str) -> List[Attendance]:
        """Obtiene toda la asistencia de una sesión"""
        return self.attendance_repository.find_by_session(session_id)

    def get_present_students(self, session_id: str) -> List[Attendance]:
        """Obtiene estudiantes presentes en una sesión"""
        return self.attendance_repository.find_present_students(session_id)

    def get_attendance_by_status(self, session_id: str, status: AttendanceStatus) -> List[Attendance]:
        """Obtiene asistencia por estado"""
        return self.attendance_repository.find_by_status(session_id, status)

    def get_student_attendance_history(self, student_id: str) -> List[Attendance]:
        """Obtiene el historial de asistencia de un estudiante"""
        return self.attendance_repository.find_by_student(student_id)


class ParticipationUseCases:
    """Casos de uso para gestión de participación"""

    def __init__(self, participation_repository: ParticipationRepository):
        self.participation_repository = participation_repository

    def record_participation(self, student_id: str, session_id: str,
                           participation_type: ParticipationType,
                           confidence: float = 1.0) -> Optional[Participation]:
        """Registra una participación del estudiante"""
        # Verificar duplicados recientes (evitar múltiples registros en poco tiempo)
        recent_participations = self.participation_repository.find_recent(session_id, minutes=1)
        for recent in recent_participations:
            if (recent.student_id == student_id and
                recent.participation_type == participation_type):
                return None  # Evitar duplicado

        participation = Participation(
            student_id=student_id,
            session_id=session_id,
            participation_type=participation_type,
            confidence=confidence
        )

        # Validar la participación
        participation.validate_participation()

        return self.participation_repository.save(participation)

    def get_student_participations(self, student_id: str, session_id: str) -> List[Participation]:
        """Obtiene participaciones de un estudiante en una sesión"""
        return self.participation_repository.find_by_student_and_session(student_id, session_id)

    def get_session_participations(self, session_id: str) -> List[Participation]:
        """Obtiene todas las participaciones de una sesión"""
        return self.participation_repository.find_by_session(session_id)

    def get_valid_participations(self, session_id: str) -> List[Participation]:
        """Obtiene participaciones válidas de una sesión"""
        return self.participation_repository.find_valid_participations(session_id)

    def calculate_student_points(self, student_id: str, session_id: str) -> int:
        """Calcula los puntos totales de un estudiante en una sesión"""
        return self.participation_repository.count_student_points(student_id, session_id)

    def get_student_participation_history(self, student_id: str) -> List[Participation]:
        """Obtiene el historial de participación de un estudiante"""
        return self.participation_repository.find_by_student(student_id)


class DetectionEventUseCases:
    """Casos de uso para eventos de detección"""

    def __init__(self, detection_event_repository: DetectionEventRepository):
        self.detection_event_repository = detection_event_repository

    def create_detection_event(self, session_id: str, event_type: str,
                             student_id: Optional[str] = None, confidence: float = 0.0,
                             coordinates: Optional[dict] = None) -> DetectionEvent:
        """Crea un nuevo evento de detección"""
        event = DetectionEvent(
            session_id=session_id,
            event_type=event_type,
            student_id=student_id,
            confidence=confidence,
            coordinates=coordinates
        )

        return self.detection_event_repository.save(event)

    def get_unprocessed_events(self, session_id: str) -> List[DetectionEvent]:
        """Obtiene eventos no procesados de una sesión"""
        return self.detection_event_repository.find_unprocessed(session_id)

    def get_events_by_type(self, session_id: str, event_type: str) -> List[DetectionEvent]:
        """Obtiene eventos por tipo"""
        return self.detection_event_repository.find_by_type(session_id, event_type)

    def mark_events_processed(self, event_ids: List[str]) -> bool:
        """Marca eventos como procesados"""
        return self.detection_event_repository.mark_as_processed(event_ids)

    def get_recent_events(self, session_id: str, minutes: int = 5) -> List[DetectionEvent]:
        """Obtiene eventos recientes"""
        return self.detection_event_repository.find_recent(session_id, minutes)

    def cleanup_old_events(self, days: int = 30) -> int:
        """Limpia eventos antiguos"""
        return self.detection_event_repository.delete_old_events(days)


class SessionMonitoringUseCases:
    """Casos de uso para monitoreo de sesiones"""

    def __init__(self, session_monitoring_repository: SessionMonitoringRepository):
        self.session_monitoring_repository = session_monitoring_repository

    def start_session_monitoring(self, session_id: str) -> SessionMonitoring:
        """Inicia el monitoreo de una sesión"""
        # Verificar si ya existe monitoreo para esta sesión
        existing_monitoring = self.session_monitoring_repository.find_by_session(session_id)
        if existing_monitoring:
            existing_monitoring.start_session_monitoring()
            return self.session_monitoring_repository.save(existing_monitoring)

        # Crear nuevo monitoreo
        monitoring = SessionMonitoring(session_id=session_id)
        monitoring.start_session_monitoring()

        return self.session_monitoring_repository.save(monitoring)

    def end_session_monitoring(self, session_id: str) -> Optional[SessionMonitoring]:
        """Finaliza el monitoreo de una sesión"""
        monitoring = self.session_monitoring_repository.find_by_session(session_id)
        if not monitoring:
            return None

        monitoring.end_session_monitoring()
        return self.session_monitoring_repository.save(monitoring)

    def update_monitoring_stats(self, session_id: str, detections_increment: int = 0,
                               participations_increment: int = 0,
                               active_students: Optional[int] = None) -> Optional[SessionMonitoring]:
        """Actualiza las estadísticas de monitoreo"""
        monitoring = self.session_monitoring_repository.find_by_session(session_id)
        if not monitoring:
            return None

        if detections_increment > 0:
            for _ in range(detections_increment):
                monitoring.increment_detections()

        if participations_increment > 0:
            for _ in range(participations_increment):
                monitoring.increment_participations()

        if active_students is not None:
            monitoring.update_active_students(active_students)

        return self.session_monitoring_repository.save(monitoring)

    def get_active_monitoring(self) -> Optional[SessionMonitoring]:
        """Obtiene el monitoreo activo actual"""
        return self.session_monitoring_repository.find_active_monitoring()

    def get_session_monitoring(self, session_id: str) -> Optional[SessionMonitoring]:
        """Obtiene el monitoreo de una sesión específica"""
        return self.session_monitoring_repository.find_by_session(session_id)

    def get_all_monitoring_records(self) -> List[SessionMonitoring]:
        """Obtiene todos los registros de monitoreo"""
        return self.session_monitoring_repository.find_all()


class RealTimeMonitoringUseCases:
    """Casos de uso para monitoreo en tiempo real - Orquestador principal"""

    def __init__(self,
                 facial_recognition_cases: FacialRecognitionUseCases,
                 attendance_cases: AttendanceUseCases,
                 participation_cases: ParticipationUseCases,
                 detection_event_cases: DetectionEventUseCases,
                 session_monitoring_cases: SessionMonitoringUseCases):
        self.facial_recognition_cases = facial_recognition_cases
        self.attendance_cases = attendance_cases
        self.participation_cases = participation_cases
        self.detection_event_cases = detection_event_cases
        self.session_monitoring_cases = session_monitoring_cases

    def process_face_detection(self, student_id: str, session_id: str,
                              confidence: float, image_path: Optional[str] = None) -> dict:
        """Procesa una detección facial completa"""
        # 1. Registrar el reconocimiento facial
        recognition = self.facial_recognition_cases.process_facial_detection(
            student_id, session_id, confidence, image_path
        )

        # 2. Marcar asistencia si es confiable
        attendance = None
        if recognition.is_confident_match():
            attendance = self.attendance_cases.mark_student_entry(student_id, session_id)

        # 3. Crear evento de detección
        event = self.detection_event_cases.create_detection_event(
            session_id, 'face_detection', student_id, confidence
        )

        # 4. Actualizar estadísticas de monitoreo
        self.session_monitoring_cases.update_monitoring_stats(
            session_id, detections_increment=1
        )

        return {
            'recognition': recognition,
            'attendance': attendance,
            'event': event,
            'success': True
        }

    def process_participation_detection(self, student_id: str, session_id: str,
                                      participation_type: ParticipationType,
                                      confidence: float = 1.0) -> dict:
        """Procesa una detección de participación completa"""
        # 1. Registrar la participación
        participation = self.participation_cases.record_participation(
            student_id, session_id, participation_type, confidence
        )

        if not participation:
            return {'success': False, 'reason': 'Duplicate participation detected'}

        # 2. Crear evento de detección
        event_type = 'hand_detection' if participation_type == ParticipationType.HAND_RAISED else 'mouth_detection'
        event = self.detection_event_cases.create_detection_event(
            session_id, event_type, student_id, confidence
        )

        # 3. Actualizar estadísticas de monitoreo
        self.session_monitoring_cases.update_monitoring_stats(
            session_id, participations_increment=1
        )

        return {
            'participation': participation,
            'event': event,
            'success': True
        }
