"""
Implementaciones concretas de repositorios usando Django ORM
Infrastructure Layer - Adaptadores para persistencia
"""
from typing import List, Optional
from datetime import datetime, timedelta
from django.db import models as dj_models
from ..domain.entities import (
    FacialRecognition, Attendance, Participation, DetectionEvent, SessionMonitoring
)
from ..domain.repositories import (
    FacialRecognitionRepository, AttendanceRepository, ParticipationRepository,
    DetectionEventRepository, SessionMonitoringRepository
)
from ..models import (
    FacialRecognition as FacialRecognitionModel,
    Attendance as AttendanceModel,
    Participation as ParticipationModel,
    DetectionEvent as DetectionEventModel,
    SessionMonitoring as SessionMonitoringModel
)


class DjangoFacialRecognitionRepository(FacialRecognitionRepository):
    """Implementación del repositorio de reconocimiento facial usando Django ORM"""

    def _model_to_entity(self, model: FacialRecognitionModel) -> FacialRecognition:
        """Convierte un modelo Django a entidad del dominio"""
        return FacialRecognition(
            id=str(model.id),
            student_id=model.student_id,
            session_id=model.session_id,
            confidence=model.confidence,
            detected_at=model.detected_at,
            image_path=model.image_path
        )

    def _entity_to_model(self, entity: FacialRecognition, model: Optional[FacialRecognitionModel] = None) -> FacialRecognitionModel:
        """Convierte una entidad del dominio a modelo Django"""
        if model is None:
            model = FacialRecognitionModel()

        if entity.id:
            model.id = entity.id
        model.student_id = entity.student_id
        model.session_id = entity.session_id
        model.confidence = entity.confidence
        model.image_path = entity.image_path

        return model

    def save(self, recognition: FacialRecognition) -> FacialRecognition:
        """Guarda un registro de reconocimiento facial"""
        model = self._entity_to_model(recognition)
        model.save()
        return self._model_to_entity(model)

    def find_by_id(self, recognition_id: str) -> Optional[FacialRecognition]:
        """Busca un reconocimiento por ID"""
        try:
            model = FacialRecognitionModel.objects.get(id=recognition_id)
            return self._model_to_entity(model)
        except FacialRecognitionModel.DoesNotExist:
            return None

    def find_by_session(self, session_id: str) -> List[FacialRecognition]:
        """Busca reconocimientos por sesión"""
        models = FacialRecognitionModel.objects.filter(session_id=session_id)
        return [self._model_to_entity(model) for model in models]

    def find_by_student_and_session(self, student_id: str, session_id: str) -> List[FacialRecognition]:
        """Busca reconocimientos por estudiante y sesión"""
        models = FacialRecognitionModel.objects.filter(
            student_id=student_id, session_id=session_id
        )
        return [self._model_to_entity(model) for model in models]

    def find_recent(self, minutes: int = 5) -> List[FacialRecognition]:
        """Busca reconocimientos recientes"""
        since = datetime.now() - timedelta(minutes=minutes)
        models = FacialRecognitionModel.objects.filter(detected_at__gte=since)
        return [self._model_to_entity(model) for model in models]

    def delete(self, recognition_id: str) -> bool:
        """Elimina un reconocimiento"""
        try:
            FacialRecognitionModel.objects.get(id=recognition_id).delete()
            return True
        except FacialRecognitionModel.DoesNotExist:
            return False


class DjangoAttendanceRepository(AttendanceRepository):
    """Implementación del repositorio de asistencia usando Django ORM"""

    def _model_to_entity(self, model: AttendanceModel) -> Attendance:
        """Convierte un modelo Django a entidad del dominio"""
        return Attendance(
            id=str(model.id),
            student_id=model.student_id,
            session_id=model.session_id,
            entry_time=model.entry_time,
            exit_time=model.exit_time,
            status=model.status,
            created_at=model.created_at,
            updated_at=model.updated_at
        )

    def _entity_to_model(self, entity: Attendance, model: Optional[AttendanceModel] = None) -> AttendanceModel:
        """Convierte una entidad del dominio a modelo Django"""
        if model is None:
            model = AttendanceModel()

        if entity.id:
            model.id = entity.id
        model.student_id = entity.student_id
        model.session_id = entity.session_id
        model.entry_time = entity.entry_time
        model.exit_time = entity.exit_time
        model.status = entity.status

        return model

    def save(self, attendance: Attendance) -> Attendance:
        """Guarda un registro de asistencia"""
        model = self._entity_to_model(attendance)
        model.save()
        return self._model_to_entity(model)

    def find_by_id(self, attendance_id: str) -> Optional[Attendance]:
        """Busca una asistencia por ID"""
        try:
            model = AttendanceModel.objects.get(id=attendance_id)
            return self._model_to_entity(model)
        except AttendanceModel.DoesNotExist:
            return None

    def find_by_student_and_session(self, student_id: str, session_id: str) -> Optional[Attendance]:
        """Busca asistencia por estudiante y sesión"""
        try:
            model = AttendanceModel.objects.get(student_id=student_id, session_id=session_id)
            return self._model_to_entity(model)
        except AttendanceModel.DoesNotExist:
            return None

    def find_by_session(self, session_id: str) -> List[Attendance]:
        """Busca todas las asistencias de una sesión"""
        models = AttendanceModel.objects.filter(session_id=session_id)
        return [self._model_to_entity(model) for model in models]

    def find_by_student(self, student_id: str) -> List[Attendance]:
        """Busca todas las asistencias de un estudiante"""
        models = AttendanceModel.objects.filter(student_id=student_id)
        return [self._model_to_entity(model) for model in models]

    def find_by_status(self, session_id: str, status) -> List[Attendance]:
        """Busca asistencias por estado en una sesión"""
        models = AttendanceModel.objects.filter(session_id=session_id, status=status)
        return [self._model_to_entity(model) for model in models]

    def find_present_students(self, session_id: str) -> List[Attendance]:
        """Busca estudiantes presentes en una sesión"""
        models = AttendanceModel.objects.filter(
            session_id=session_id,
            status__in=['present', 'late']
        )
        return [self._model_to_entity(model) for model in models]

    def delete(self, attendance_id: str) -> bool:
        """Elimina un registro de asistencia"""
        try:
            AttendanceModel.objects.get(id=attendance_id).delete()
            return True
        except AttendanceModel.DoesNotExist:
            return False


class DjangoParticipationRepository(ParticipationRepository):
    """Implementación del repositorio de participación usando Django ORM"""

    def _model_to_entity(self, model: ParticipationModel) -> Participation:
        """Convierte un modelo Django a entidad del dominio"""
        return Participation(
            id=str(model.id),
            student_id=model.student_id,
            session_id=model.session_id,
            participation_type=model.participation_type,
            detected_at=model.detected_at,
            confidence=model.confidence,
            points_awarded=model.points_awarded,
            is_valid=model.is_valid,
            created_at=model.created_at
        )

    def _entity_to_model(self, entity: Participation, model: Optional[ParticipationModel] = None) -> ParticipationModel:
        """Convierte una entidad del dominio a modelo Django"""
        if model is None:
            model = ParticipationModel()

        if entity.id:
            model.id = entity.id
        model.student_id = entity.student_id
        model.session_id = entity.session_id
        model.participation_type = entity.participation_type
        model.confidence = entity.confidence
        model.points_awarded = entity.points_awarded
        model.is_valid = entity.is_valid

        return model

    def save(self, participation: Participation) -> Participation:
        """Guarda un registro de participación"""
        model = self._entity_to_model(participation)
        model.save()
        return self._model_to_entity(model)

    def find_by_id(self, participation_id: str) -> Optional[Participation]:
        """Busca una participación por ID"""
        try:
            model = ParticipationModel.objects.get(id=participation_id)
            return self._model_to_entity(model)
        except ParticipationModel.DoesNotExist:
            return None

    def find_by_student_and_session(self, student_id: str, session_id: str) -> List[Participation]:
        """Busca participaciones por estudiante y sesión"""
        models = ParticipationModel.objects.filter(student_id=student_id, session_id=session_id)
        return [self._model_to_entity(model) for model in models]

    def find_by_session(self, session_id: str) -> List[Participation]:
        """Busca todas las participaciones de una sesión"""
        models = ParticipationModel.objects.filter(session_id=session_id)
        return [self._model_to_entity(model) for model in models]

    def find_by_student(self, student_id: str) -> List[Participation]:
        """Busca todas las participaciones de un estudiante"""
        models = ParticipationModel.objects.filter(student_id=student_id)
        return [self._model_to_entity(model) for model in models]

    def find_valid_participations(self, session_id: str) -> List[Participation]:
        """Busca participaciones válidas de una sesión"""
        models = ParticipationModel.objects.filter(session_id=session_id, is_valid=True)
        return [self._model_to_entity(model) for model in models]

    def count_student_points(self, student_id: str, session_id: str) -> int:
        """Cuenta los puntos de un estudiante en una sesión"""
        result = ParticipationModel.objects.filter(
            student_id=student_id,
            session_id=session_id,
            is_valid=True
        ).aggregate(total_points=dj_models.Sum('points_awarded'))
        return result['total_points'] or 0

    def find_recent(self, session_id: str, minutes: int = 1) -> List[Participation]:
        """Busca participaciones recientes para evitar duplicados"""
        since = datetime.now() - timedelta(minutes=minutes)
        models = ParticipationModel.objects.filter(
            session_id=session_id,
            detected_at__gte=since
        )
        return [self._model_to_entity(model) for model in models]

    def delete(self, participation_id: str) -> bool:
        """Elimina un registro de participación"""
        try:
            ParticipationModel.objects.get(id=participation_id).delete()
            return True
        except ParticipationModel.DoesNotExist:
            return False


class DjangoDetectionEventRepository(DetectionEventRepository):
    """Implementación del repositorio de eventos de detección usando Django ORM"""

    def _model_to_entity(self, model: DetectionEventModel) -> DetectionEvent:
        """Convierte un modelo Django a entidad del dominio"""
        return DetectionEvent(
            id=str(model.id),
            session_id=model.session_id,
            event_type=model.event_type,
            student_id=model.student_id,
            confidence=model.confidence,
            coordinates=model.coordinates,
            timestamp=model.timestamp,
            processed=model.processed
        )

    def _entity_to_model(self, entity: DetectionEvent, model: Optional[DetectionEventModel] = None) -> DetectionEventModel:
        """Convierte una entidad del dominio a modelo Django"""
        if model is None:
            model = DetectionEventModel()

        if entity.id:
            model.id = entity.id
        model.session_id = entity.session_id
        model.event_type = entity.event_type
        model.student_id = entity.student_id
        model.confidence = entity.confidence
        model.coordinates = entity.coordinates
        model.processed = entity.processed

        return model

    def save(self, event: DetectionEvent) -> DetectionEvent:
        """Guarda un evento de detección"""
        model = self._entity_to_model(event)
        model.save()
        return self._model_to_entity(model)

    def find_by_id(self, event_id: str) -> Optional[DetectionEvent]:
        """Busca un evento por ID"""
        try:
            model = DetectionEventModel.objects.get(id=event_id)
            return self._model_to_entity(model)
        except DetectionEventModel.DoesNotExist:
            return None

    def find_by_session(self, session_id: str) -> List[DetectionEvent]:
        """Busca eventos por sesión"""
        models = DetectionEventModel.objects.filter(session_id=session_id)
        return [self._model_to_entity(model) for model in models]

    def find_unprocessed(self, session_id: str) -> List[DetectionEvent]:
        """Busca eventos no procesados de una sesión"""
        models = DetectionEventModel.objects.filter(session_id=session_id, processed=False)
        return [self._model_to_entity(model) for model in models]

    def find_by_type(self, session_id: str, event_type: str) -> List[DetectionEvent]:
        """Busca eventos por tipo"""
        models = DetectionEventModel.objects.filter(session_id=session_id, event_type=event_type)
        return [self._model_to_entity(model) for model in models]

    def find_recent(self, session_id: str, minutes: int = 5) -> List[DetectionEvent]:
        """Busca eventos recientes"""
        since = datetime.now() - timedelta(minutes=minutes)
        models = DetectionEventModel.objects.filter(
            session_id=session_id,
            timestamp__gte=since
        )
        return [self._model_to_entity(model) for model in models]

    def mark_as_processed(self, event_ids: List[str]) -> bool:
        """Marca eventos como procesados"""
        try:
            DetectionEventModel.objects.filter(id__in=event_ids).update(processed=True)
            return True
        except Exception:
            return False

    def delete_old_events(self, days: int = 30) -> int:
        """Elimina eventos antiguos"""
        cutoff_date = datetime.now() - timedelta(days=days)
        deleted_count, _ = DetectionEventModel.objects.filter(timestamp__lt=cutoff_date).delete()
        return deleted_count


class DjangoSessionMonitoringRepository(SessionMonitoringRepository):
    """Implementación del repositorio de monitoreo de sesiones usando Django ORM"""

    def _model_to_entity(self, model: SessionMonitoringModel) -> SessionMonitoring:
        """Convierte un modelo Django a entidad del dominio"""
        return SessionMonitoring(
            id=str(model.id),
            session_id=model.session_id,
            total_detections=model.total_detections,
            total_participations=model.total_participations,
            active_students=model.active_students,
            start_monitoring=model.start_monitoring,
            end_monitoring=model.end_monitoring,
            # is_active removed from model; do not rely on it
            is_active=False
        )

    def _entity_to_model(self, entity: SessionMonitoring, model: Optional[SessionMonitoringModel] = None) -> SessionMonitoringModel:
        """Convierte una entidad del dominio a modelo Django"""
        if model is None:
            model = SessionMonitoringModel()

        if entity.id:
            model.id = entity.id
        model.session_id = entity.session_id
        model.total_detections = entity.total_detections
        model.total_participations = entity.total_participations
        model.active_students = entity.active_students
        model.start_monitoring = entity.start_monitoring
        model.end_monitoring = entity.end_monitoring
    # entity does not have is_active; avoid setting model.is_active here

        return model

    def save(self, monitoring: SessionMonitoring) -> SessionMonitoring:
        """Guarda un registro de monitoreo"""
        model = self._entity_to_model(monitoring)
        model.save()
        return self._model_to_entity(model)

    def find_by_id(self, monitoring_id: str) -> Optional[SessionMonitoring]:
        """Busca un monitoreo por ID"""
        try:
            model = SessionMonitoringModel.objects.get(id=monitoring_id)
            return self._model_to_entity(model)
        except SessionMonitoringModel.DoesNotExist:
            return None

    def find_by_session(self, session_id: str) -> Optional[SessionMonitoring]:
        """Busca el monitoreo de una sesión"""
        try:
            model = SessionMonitoringModel.objects.get(session_id=session_id)
            return self._model_to_entity(model)
        except SessionMonitoringModel.DoesNotExist:
            return None

    def find_active_monitoring(self) -> Optional[SessionMonitoring]:
        """Busca el monitoreo activo actual"""
        # 'is_active' field may have been removed. If it exists, prefer it; otherwise
        # try to infer active monitoring by start/end times.
        try:
            # Infer active monitoring by start/end timestamps
            from datetime import datetime
            now = datetime.now()
            models = SessionMonitoringModel.objects.filter(start_monitoring__isnull=False, end_monitoring__isnull=False)
            for m in models:
                if m.start_monitoring and m.end_monitoring and m.start_monitoring <= now <= m.end_monitoring:
                    return self._model_to_entity(m)
            return None
        except Exception:
            return None

    def find_all(self) -> List[SessionMonitoring]:
        """Retorna todos los monitoreos"""
        models = SessionMonitoringModel.objects.all()
        return [self._model_to_entity(model) for model in models]

    def delete(self, monitoring_id: str) -> bool:
        """Elimina un registro de monitoreo"""
        try:
            SessionMonitoringModel.objects.get(id=monitoring_id).delete()
            return True
        except SessionMonitoringModel.DoesNotExist:
            return False
