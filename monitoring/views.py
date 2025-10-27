"""
Views para Monitoring - Presentation Layer
Implementa las vistas web para monitoreo en tiempo real
"""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.urls import reverse
from django.utils import timezone
from .infrastructure.repositories import (
    DjangoFacialRecognitionRepository, DjangoAttendanceRepository,
    DjangoParticipationRepository, DjangoDetectionEventRepository,
    DjangoSessionMonitoringRepository
)
from .application.use_cases import (
    FacialRecognitionUseCases, AttendanceUseCases, ParticipationUseCases,
    DetectionEventUseCases, SessionMonitoringUseCases
)
from .forms import FacialImageForm
from django.conf import settings
from django.http import HttpResponseForbidden
import uuid


# Inicializar repositorios y casos de uso
facial_recognition_repo = DjangoFacialRecognitionRepository()
attendance_repo = DjangoAttendanceRepository()
participation_repo = DjangoParticipationRepository()
detection_event_repo = DjangoDetectionEventRepository()
session_monitoring_repo = DjangoSessionMonitoringRepository()

facial_cases = FacialRecognitionUseCases(facial_recognition_repo)
attendance_cases = AttendanceUseCases(attendance_repo)
participation_cases = ParticipationUseCases(participation_repo)
detection_cases = DetectionEventUseCases(detection_event_repo)
monitoring_cases = SessionMonitoringUseCases(session_monitoring_repo)


def monitoring_dashboard(request):
    """Dashboard principal de monitoreo"""
    active_monitoring = monitoring_cases.get_active_monitoring()
    recent_recognitions = facial_cases.get_recent_recognitions(10)

    context = {
        'title': 'Dashboard de Monitoreo',
        'active_monitoring': active_monitoring,
        'recent_recognitions': recent_recognitions,
    }
    return render(request, 'monitoring/dashboard.html', context)


def upload_recognition_image(request):
    """Vista para subir una imagen y asociarla a un reconocimiento facial"""
    if not request.user.is_authenticated:
        return HttpResponseForbidden("Autenticación requerida")

    if request.method == 'POST':
        form = FacialImageForm(request.POST, request.FILES)
        if form.is_valid():
            # Crear un registro de FacialRecognition usando el repo
            student_id = form.cleaned_data.get('student_id') or ''
            session_id = form.cleaned_data.get('session_id')
            image = form.cleaned_data.get('image')

            # Guardar usando el repositorio de Django
            try:
                # El repositorio espera una entidad del dominio; para simplicidad,
                # creamos el modelo directamente
                from .models import FacialRecognition

                fr = FacialRecognition.objects.create(
                    student_id=student_id,
                    session_id=str(session_id) if session_id else uuid.uuid4(),
                    confidence=1.0,
                    image=image
                )
                # Guardar archivo y registro
                fr.save()
                messages.success(request, 'Imagen subida y asociada correctamente')
                return redirect('monitoring:dashboard')
            except Exception as e:
                messages.error(request, f'Error al guardar la imagen: {e}')
    else:
        form = FacialImageForm()

    context = {
        'title': 'Subir Imagen de Reconocimiento',
        'form': form,
    }
    return render(request, 'monitoring/upload_image.html', context)


def active_sessions(request):
    """Lista de sesiones activas"""
    # Obtener sesiones activas desde user_management
    from ..user_management.infrastructure.repositories import DjangoSessionRepository
    from ..user_management.application.use_cases import SessionUseCases

    session_repo = DjangoSessionRepository()
    session_cases = SessionUseCases(session_repo)
    active_session = session_cases.get_active_session()

    context = {
        'title': 'Sesiones Activas',
        'active_session': active_session,
    }
    return render(request, 'monitoring/active_sessions.html', context)


def session_monitoring(request, session_id):
    """Vista de monitoreo en tiempo real para una sesión"""
    session_monitoring = monitoring_cases.get_monitoring_by_session(str(session_id))
    attendances = attendance_cases.get_attendance_by_session(str(session_id))
    participations = participation_cases.get_participations_by_session(str(session_id))
    recent_events = detection_cases.get_unprocessed_events(str(session_id))

    context = {
        'title': f'Monitoreo - Sesión {session_id}',
        'session_id': session_id,
        'monitoring': session_monitoring,
        'attendances': attendances,
        'participations': participations,
        'recent_events': recent_events,
    }
    return render(request, 'monitoring/session_monitoring.html', context)


def start_monitoring(request, session_id):
    """Iniciar monitoreo de una sesión"""
    if request.method == 'POST':
        try:
            monitoring = monitoring_cases.get_monitoring_by_session(str(session_id))
            if not monitoring:
                # Crear nuevo monitoreo si no existe
                from ..monitoring.domain.entities import SessionMonitoring
                monitoring = SessionMonitoring(session_id=str(session_id))

            monitoring_cases.start_monitoring(monitoring)
            messages.success(request, 'Monitoreo iniciado correctamente')
        except Exception as e:
            messages.error(request, f'Error al iniciar monitoreo: {str(e)}')

    return redirect('monitoring:session_monitoring', session_id=session_id)


def end_monitoring(request, session_id):
    """Finalizar monitoreo de una sesión"""
    if request.method == 'POST':
        try:
            monitoring = monitoring_cases.get_monitoring_by_session(str(session_id))
            if monitoring:
                monitoring_cases.end_monitoring(monitoring)
                messages.success(request, 'Monitoreo finalizado correctamente')
            else:
                messages.error(request, 'No hay monitoreo activo para esta sesión')
        except Exception as e:
            messages.error(request, f'Error al finalizar monitoreo: {str(e)}')

    return redirect('monitoring:session_monitoring', session_id=session_id)


def session_stats(request, session_id):
    """Estadísticas de una sesión"""
    monitoring = monitoring_cases.get_monitoring_by_session(str(session_id))
    attendances = attendance_cases.get_attendance_by_session(str(session_id))
    participations = participation_cases.get_participations_by_session(str(session_id))

    # Calcular estadísticas
    total_students = len(attendances)
    present_students = len([a for a in attendances if a.is_present])
    total_participations = sum(p.points_awarded for p in participations)

    context = {
        'title': f'Estadísticas - Sesión {session_id}',
        'session_id': session_id,
        'monitoring': monitoring,
        'total_students': total_students,
        'present_students': present_students,
        'total_participations': total_participations,
        'attendances': attendances,
        'participations': participations,
    }
    return render(request, 'monitoring/session_stats.html', context)
