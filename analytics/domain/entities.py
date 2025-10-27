"""
Entidades del dominio para Analytics
Contiene la lógica de negocio pura para cálculos, reportes y estadísticas
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List, Dict, Any
import uuid
from enum import Enum


class ReportType(Enum):
    """Tipos de reportes"""
    ATTENDANCE = "attendance"
    PARTICIPATION = "participation"
    COMBINED = "combined"
    SUMMARY = "summary"


class ReportFormat(Enum):
    """Formatos de reportes"""
    PDF = "pdf"
    EXCEL = "excel"
    CSV = "csv"
    JSON = "json"


@dataclass
class ParticipationScore:
    """Entidad para puntuación de participación"""
    id: Optional[str] = None
    student_id: str = ""
    session_id: str = ""
    total_points: int = 0
    total_participations: int = 0
    participation_percentage: float = 0.0
    average_confidence: float = 0.0
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def __post_init__(self):
        if self.id is None:
            self.id = str(uuid.uuid4())
        if self.created_at is None:
            self.created_at = datetime.now()
        self.updated_at = datetime.now()
    
    def calculate_percentage(self, total_session_participations: int) -> None:
        """Calcula el porcentaje de participación"""
        if total_session_participations > 0:
            self.participation_percentage = (self.total_participations / total_session_participations) * 100
        else:
            self.participation_percentage = 0.0
        self.updated_at = datetime.now()
    
    def update_score(self, points: int, participations: int, avg_confidence: float) -> None:
        """Actualiza la puntuación"""
        self.total_points = points
        self.total_participations = participations
        self.average_confidence = avg_confidence
        self.updated_at = datetime.now()
    
    @property
    def points_per_participation(self) -> float:
        """Retorna puntos promedio por participación"""
        if self.total_participations > 0:
            return self.total_points / self.total_participations
        return 0.0


@dataclass
class AttendanceStatistics:
    """Entidad para estadísticas de asistencia"""
    id: Optional[str] = None
    session_id: str = ""
    total_students: int = 0
    present_students: int = 0
    absent_students: int = 0
    late_students: int = 0
    attendance_percentage: float = 0.0
    average_duration_minutes: float = 0.0
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def __post_init__(self):
        if self.id is None:
            self.id = str(uuid.uuid4())
        if self.created_at is None:
            self.created_at = datetime.now()
        self.updated_at = datetime.now()
    
    def calculate_statistics(self) -> None:
        """Calcula las estadísticas de asistencia"""
        if self.total_students > 0:
            self.attendance_percentage = ((self.present_students + self.late_students) / self.total_students) * 100
        else:
            self.attendance_percentage = 0.0
        
        self.absent_students = self.total_students - self.present_students - self.late_students
        self.updated_at = datetime.now()
    
    def update_duration(self, avg_duration: float) -> None:
        """Actualiza la duración promedio"""
        self.average_duration_minutes = avg_duration
        self.updated_at = datetime.now()


@dataclass
class SessionReport:
    """Entidad para reportes de sesión"""
    id: Optional[str] = None
    session_id: str = ""
    report_type: ReportType = ReportType.COMBINED
    title: str = ""
    description: str = ""
    data: Dict[str, Any] = None
    generated_at: Optional[datetime] = None
    generated_by: str = ""
    file_path: Optional[str] = None
    file_format: ReportFormat = ReportFormat.PDF
    
    def __post_init__(self):
        if self.id is None:
            self.id = str(uuid.uuid4())
        if self.generated_at is None:
            self.generated_at = datetime.now()
        if self.data is None:
            self.data = {}
    
    def add_data(self, key: str, value: Any) -> None:
        """Añade datos al reporte"""
        self.data[key] = value
    
    def set_file_path(self, path: str) -> None:
        """Establece la ruta del archivo generado"""
        self.file_path = path
    
    @property
    def is_generated(self) -> bool:
        """Verifica si el reporte ha sido generado"""
        return self.file_path is not None


@dataclass
class StudentAnalytics:
    """Entidad para análisis de estudiante"""
    id: Optional[str] = None
    student_id: str = ""
    total_sessions: int = 0
    attended_sessions: int = 0
    total_participations: int = 0
    total_points: int = 0
    attendance_rate: float = 0.0
    participation_rate: float = 0.0
    average_points_per_session: float = 0.0
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def __post_init__(self):
        if self.id is None:
            self.id = str(uuid.uuid4())
        if self.created_at is None:
            self.created_at = datetime.now()
        self.updated_at = datetime.now()
    
    def calculate_rates(self) -> None:
        """Calcula las tasas de asistencia y participación"""
        if self.total_sessions > 0:
            self.attendance_rate = (self.attended_sessions / self.total_sessions) * 100
            self.average_points_per_session = self.total_points / self.total_sessions
        else:
            self.attendance_rate = 0.0
            self.average_points_per_session = 0.0
        
        if self.attended_sessions > 0:
            self.participation_rate = (self.total_participations / self.attended_sessions) * 100
        else:
            self.participation_rate = 0.0
        
        self.updated_at = datetime.now()
    
    def update_statistics(self, sessions: int, attended: int, participations: int, points: int) -> None:
        """Actualiza las estadísticas del estudiante"""
        self.total_sessions = sessions
        self.attended_sessions = attended
        self.total_participations = participations
        self.total_points = points
        self.calculate_rates()


@dataclass
class CourseAnalytics:
    """Entidad para análisis de curso"""
    id: Optional[str] = None
    course_id: str = ""
    total_sessions: int = 0
    total_students: int = 0
    average_attendance_rate: float = 0.0
    average_participation_rate: float = 0.0
    total_participations: int = 0
    most_active_student_id: Optional[str] = None
    least_active_student_id: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def __post_init__(self):
        if self.id is None:
            self.id = str(uuid.uuid4())
        if self.created_at is None:
            self.created_at = datetime.now()
        self.updated_at = datetime.now()
    
    def calculate_averages(self, attendance_rates: List[float], participation_rates: List[float]) -> None:
        """Calcula los promedios del curso"""
        if attendance_rates:
            self.average_attendance_rate = sum(attendance_rates) / len(attendance_rates)
        else:
            self.average_attendance_rate = 0.0
        
        if participation_rates:
            self.average_participation_rate = sum(participation_rates) / len(participation_rates)
        else:
            self.average_participation_rate = 0.0
        
        self.updated_at = datetime.now()
    
    def set_activity_leaders(self, most_active: str, least_active: str) -> None:
        """Establece los estudiantes más y menos activos"""
        self.most_active_student_id = most_active
        self.least_active_student_id = least_active
        self.updated_at = datetime.now()


@dataclass
class ReportChart:
    """Entidad para gráficos de reportes"""
    id: Optional[str] = None
    report_id: str = ""
    chart_type: str = ""  # 'bar', 'pie', 'line', 'scatter'
    title: str = ""
    data: Dict[str, Any] = None
    config: Dict[str, Any] = None
    image_path: Optional[str] = None
    created_at: Optional[datetime] = None
    
    def __post_init__(self):
        if self.id is None:
            self.id = str(uuid.uuid4())
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.data is None:
            self.data = {}
        if self.config is None:
            self.config = {}
    
    def set_chart_data(self, labels: List[str], values: List[float], **kwargs) -> None:
        """Establece los datos del gráfico"""
        self.data = {
            'labels': labels,
            'values': values,
            **kwargs
        }
    
    def set_chart_config(self, **config) -> None:
        """Establece la configuración del gráfico"""
        self.config.update(config)
    
    def set_image_path(self, path: str) -> None:
        """Establece la ruta de la imagen generada"""
        self.image_path = path
    
    @property
    def is_generated(self) -> bool:
        """Verifica si el gráfico ha sido generado"""
        return self.image_path is not None


@dataclass
class PerformanceMetrics:
    """Entidad para métricas de rendimiento"""
    id: Optional[str] = None
    entity_id: str = ""  # ID del estudiante, curso o sesión
    entity_type: str = ""  # 'student', 'course', 'session'
    metrics: Dict[str, float] = None
    calculated_at: Optional[datetime] = None
    period_start: Optional[datetime] = None
    period_end: Optional[datetime] = None
    
    def __post_init__(self):
        if self.id is None:
            self.id = str(uuid.uuid4())
        if self.calculated_at is None:
            self.calculated_at = datetime.now()
        if self.metrics is None:
            self.metrics = {}
    
    def add_metric(self, name: str, value: float) -> None:
        """Añade una métrica"""
        self.metrics[name] = value
    
    def get_metric(self, name: str) -> Optional[float]:
        """Obtiene una métrica"""
        return self.metrics.get(name)
    
    def calculate_composite_score(self, weights: Dict[str, float]) -> float:
        """Calcula un puntaje compuesto basado en pesos"""
        total_score = 0.0
        total_weight = 0.0
        
        for metric_name, weight in weights.items():
            if metric_name in self.metrics:
                total_score += self.metrics[metric_name] * weight
                total_weight += weight
        
        return total_score / total_weight if total_weight > 0 else 0.0
