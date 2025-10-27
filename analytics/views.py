from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from monitoring.models import SessionMonitoring, Participation, Attendance
from user_management.models import Student, Course
import json
from datetime import datetime, timedelta


@login_required
def analytics_dashboard(request):
    """Vista del dashboard principal de analytics"""
    # Obtener estadísticas generales
    total_sessions = SessionMonitoring.objects.count()
    total_students = Student.objects.count()
    total_participations = Participation.objects.count()
    total_attendances = Attendance.objects.count()

    context = {
        'total_sessions': total_sessions,
        'total_students': total_students,
        'total_participations': total_participations,
        'total_attendances': total_attendances,
    }

    return render(request, 'analytics/dashboard.html', context)


@login_required
def reports_list(request):
    """Lista de reportes disponibles"""
    # Obtener sesiones recientes para generar reportes
    recent_sessions = SessionMonitoring.objects.filter(
        created_at__gte=datetime.now() - timedelta(days=30)
    ).order_by('-created_at')

    context = {
        'recent_sessions': recent_sessions,
    }

    return render(request, 'analytics/reports_list.html', context)


@login_required
def report_detail(request, report_id):
    """Detalle de un reporte específico"""
    # Por ahora, devolver un reporte básico
    context = {
        'report_id': report_id,
        'report_data': {
            'title': f'Reporte {report_id}',
            'generated_at': datetime.now(),
        }
    }

    return render(request, 'analytics/report_detail.html', context)


@login_required
@require_http_methods(["POST"])
def generate_report(request, session_id):
    """Genera un reporte para una sesión específica"""
    try:
        session = get_object_or_404(SessionMonitoring, id=session_id)

        # Generar datos del reporte
        participations = Participation.objects.filter(session_id=session_id)
        attendances = Attendance.objects.filter(session_id=session_id)

        report_data = {
            'session_id': str(session_id),
            'total_participations': participations.count(),
            'total_attendances': attendances.count(),
            'participation_types': {},
            'attendance_status': {},
        }

        # Contar tipos de participación
        for p in participations:
            p_type = p.participation_type
            if p_type not in report_data['participation_types']:
                report_data['participation_types'][p_type] = 0
            report_data['participation_types'][p_type] += 1

        # Contar estados de asistencia
        for a in attendances:
            status = a.status
            if status not in report_data['attendance_status']:
                report_data['attendance_status'][status] = 0
            report_data['attendance_status'][status] += 1

        return JsonResponse({
            'success': True,
            'report': report_data
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@login_required
def student_stats(request, student_id):
    """Estadísticas de un estudiante específico"""
    student = get_object_or_404(Student, id=student_id)

    # Obtener estadísticas del estudiante
    total_participations = Participation.objects.filter(student_id=student_id).count()
    total_attendances = Attendance.objects.filter(student_id=student_id).count()

    context = {
        'student': student,
        'total_participations': total_participations,
        'total_attendances': total_attendances,
    }

    return render(request, 'analytics/student_stats.html', context)


@login_required
def course_stats(request, course_id):
    """Estadísticas de un curso específico"""
    course = get_object_or_404(Course, id=course_id)

    # Obtener estadísticas del curso
    sessions = SessionMonitoring.objects.filter(course_id=course_id)
    total_sessions = sessions.count()
    total_participations = Participation.objects.filter(session_id__in=sessions.values('id')).count()
    total_attendances = Attendance.objects.filter(session_id__in=sessions.values('id')).count()

    context = {
        'course': course,
        'total_sessions': total_sessions,
        'total_participations': total_participations,
        'total_attendances': total_attendances,
    }

    return render(request, 'analytics/course_stats.html', context)


@login_required
def session_stats(request, session_id):
    """Estadísticas de una sesión específica"""
    session = get_object_or_404(SessionMonitoring, id=session_id)

    # Obtener estadísticas de la sesión
    participations = Participation.objects.filter(session_id=session_id)
    attendances = Attendance.objects.filter(session_id=session_id)

    context = {
        'session': session,
        'total_participations': participations.count(),
        'total_attendances': attendances.count(),
        'participations': participations,
        'attendances': attendances,
    }

    return render(request, 'analytics/session_stats.html', context)


@login_required
def participation_chart(request, session_id):
    """Gráfico de participación para una sesión"""
    participations = Participation.objects.filter(session_id=session_id)

    # Preparar datos para el gráfico
    chart_data = {
        'labels': [],
        'data': [],
    }

    participation_counts = {}
    for p in participations:
        p_type = p.participation_type
        if p_type not in participation_counts:
            participation_counts[p_type] = 0
        participation_counts[p_type] += 1

    for p_type, count in participation_counts.items():
        chart_data['labels'].append(p_type)
        chart_data['data'].append(count)

    return JsonResponse(chart_data)


@login_required
def attendance_chart(request, session_id):
    """Gráfico de asistencia para una sesión"""
    attendances = Attendance.objects.filter(session_id=session_id)

    # Preparar datos para el gráfico
    chart_data = {
        'labels': [],
        'data': [],
    }

    attendance_counts = {}
    for a in attendances:
        status = a.status
        if status not in attendance_counts:
            attendance_counts[status] = 0
        attendance_counts[status] += 1

    for status, count in attendance_counts.items():
        chart_data['labels'].append(status)
        chart_data['data'].append(count)

    return JsonResponse(chart_data)
