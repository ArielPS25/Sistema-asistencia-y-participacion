"""
Casos de uso para Analytics
Contiene la lógica de aplicación para cálculos, reportes y estadísticas
"""
from typing import List, Optional, Dict, Any
from datetime import datetime
from ..domain.entities import (
    ParticipationScore, AttendanceStatistics, SessionReport, 
    StudentAnalytics, CourseAnalytics, ReportChart, PerformanceMetrics,
    ReportType, ReportFormat
)


class ParticipationScoreUseCases:
    """Casos de uso para puntuación de participación"""
    
    def __init__(self, repository):
        self.repository = repository
    
    def calculate_student_score(self, student_id: str, session_id: str, 
                               points: int, participations: int, 
                               avg_confidence: float) -> ParticipationScore:
        """Calcula la puntuación de participación de un estudiante"""
        score = ParticipationScore(
            student_id=student_id,
            session_id=session_id
        )
        score.update_score(points, participations, avg_confidence)
        return self.repository.save(score)
    
    def get_student_scores(self, student_id: str) -> List[ParticipationScore]:
        """Obtiene todas las puntuaciones de un estudiante"""
        return self.repository.find_by_student(student_id)
    
    def get_session_scores(self, session_id: str) -> List[ParticipationScore]:
        """Obtiene todas las puntuaciones de una sesión"""
        return self.repository.find_by_session(session_id)


class AttendanceStatisticsUseCases:
    """Casos de uso para estadísticas de asistencia"""
    
    def __init__(self, repository):
        self.repository = repository
    
    def calculate_session_statistics(self, session_id: str, total_students: int,
                                   present: int, late: int) -> AttendanceStatistics:
        """Calcula estadísticas de asistencia para una sesión"""
        stats = AttendanceStatistics(
            session_id=session_id,
            total_students=total_students,
            present_students=present,
            late_students=late
        )
        stats.calculate_statistics()
        return self.repository.save(stats)
    
    def get_session_statistics(self, session_id: str) -> Optional[AttendanceStatistics]:
        """Obtiene estadísticas de una sesión"""
        return self.repository.find_by_session(session_id)


class ReportGenerationUseCases:
    """Casos de uso para generación de reportes"""
    
    def __init__(self, repository):
        self.repository = repository
    
    def create_session_report(self, session_id: str, report_type: ReportType,
                            title: str, data: Dict[str, Any]) -> SessionReport:
        """Crea un reporte de sesión"""
        report = SessionReport(
            session_id=session_id,
            report_type=report_type,
            title=title,
            data=data
        )
        return self.repository.save(report)
    
    def generate_attendance_report(self, session_id: str) -> SessionReport:
        """Genera reporte de asistencia"""
        # Lógica para recopilar datos de asistencia
        data = {
            'type': 'attendance',
            'session_id': session_id,
            'generated_at': str(datetime.now())
        }
        
        return self.create_session_report(
            session_id, 
            ReportType.ATTENDANCE, 
            f"Reporte de Asistencia - Sesión {session_id}",
            data
        )
    
    def get_reports_by_session(self, session_id: str) -> List[SessionReport]:
        """Obtiene reportes de una sesión"""
        return self.repository.find_by_session(session_id)


class StudentAnalyticsUseCases:
    """Casos de uso para análisis de estudiantes"""
    
    def __init__(self, repository):
        self.repository = repository
    
    def calculate_student_analytics(self, student_id: str, sessions: int,
                                  attended: int, participations: int, 
                                  points: int) -> StudentAnalytics:
        """Calcula análisis de un estudiante"""
        analytics = StudentAnalytics(student_id=student_id)
        analytics.update_statistics(sessions, attended, participations, points)
        return self.repository.save(analytics)
    
    def get_student_analytics(self, student_id: str) -> Optional[StudentAnalytics]:
        """Obtiene análisis de un estudiante"""
        return self.repository.find_by_student(student_id)


class CourseAnalyticsUseCases:
    """Casos de uso para análisis de cursos"""
    
    def __init__(self, repository):
        self.repository = repository
    
    def calculate_course_analytics(self, course_id: str, sessions: int,
                                 students: int, attendance_rates: List[float],
                                 participation_rates: List[float]) -> CourseAnalytics:
        """Calcula análisis de un curso"""
        analytics = CourseAnalytics(
            course_id=course_id,
            total_sessions=sessions,
            total_students=students
        )
        analytics.calculate_averages(attendance_rates, participation_rates)
        return self.repository.save(analytics)
    
    def get_course_analytics(self, course_id: str) -> Optional[CourseAnalytics]:
        """Obtiene análisis de un curso"""
        return self.repository.find_by_course(course_id)


class ChartGenerationUseCases:
    """Casos de uso para generación de gráficos"""
    
    def __init__(self, repository):
        self.repository = repository
    
    def create_participation_chart(self, report_id: str, student_data: Dict[str, int]) -> ReportChart:
        """Crea gráfico de participación"""
        chart = ReportChart(
            report_id=report_id,
            chart_type='bar',
            title='Participación por Estudiante'
        )
        
        labels = list(student_data.keys())
        values = list(student_data.values())
        chart.set_chart_data(labels, values)
        
        return self.repository.save(chart)
    
    def create_attendance_chart(self, report_id: str, attendance_data: Dict[str, int]) -> ReportChart:
        """Crea gráfico de asistencia"""
        chart = ReportChart(
            report_id=report_id,
            chart_type='pie',
            title='Distribución de Asistencia'
        )
        
        labels = list(attendance_data.keys())
        values = list(attendance_data.values())
        chart.set_chart_data(labels, values)
        
        return self.repository.save(chart)


class PerformanceMetricsUseCases:
    """Casos de uso para métricas de rendimiento"""
    
    def __init__(self, repository):
        self.repository = repository
    
    def calculate_student_metrics(self, student_id: str, 
                                attendance_rate: float, 
                                participation_rate: float,
                                avg_points: float) -> PerformanceMetrics:
        """Calcula métricas de rendimiento de un estudiante"""
        metrics = PerformanceMetrics(
            entity_id=student_id,
            entity_type='student'
        )
        
        metrics.add_metric('attendance_rate', attendance_rate)
        metrics.add_metric('participation_rate', participation_rate)
        metrics.add_metric('average_points', avg_points)
        
        # Calcular puntaje compuesto
        weights = {
            'attendance_rate': 0.4,
            'participation_rate': 0.4,
            'average_points': 0.2
        }
        composite_score = metrics.calculate_composite_score(weights)
        metrics.add_metric('composite_score', composite_score)
        
        return self.repository.save(metrics)
    
    def get_entity_metrics(self, entity_id: str, entity_type: str) -> Optional[PerformanceMetrics]:
        """Obtiene métricas de una entidad"""
        return self.repository.find_by_entity(entity_id, entity_type)
