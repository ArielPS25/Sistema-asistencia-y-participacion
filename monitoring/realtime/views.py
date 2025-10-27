from django.shortcuts import render
from django.http import StreamingHttpResponse, JsonResponse
from django.contrib.auth.decorators import login_required
from .video_stream import get_stream
from .video_stream import _HAS_FACE_RECOG
import json
from user_management.infrastructure.repositories import DjangoStudentRepository
from user_management.application.use_cases import StudentUseCases
import time
import numpy as np

# Prepare student use case (lightweight instantiation)
student_repo = DjangoStudentRepository()
student_cases = StudentUseCases(student_repo)

@login_required
def realtime_monitor(request):
    """Vista principal del monitor en tiempo real."""
    return render(request, 'monitoring/realtime/monitor.html', {
        'title': 'Monitoreo en Tiempo Real'
    })

@login_required
def start_stream(request):
    """Inicia el stream de video."""
    try:
        stream = get_stream()
        stream.start()
        # load known student encodings so recognition works immediately
        try:
            stream.load_known_encodings(student_cases)
        except Exception:
            pass
        return JsonResponse({'status': 'success'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)})


@login_required
def enroll_student(request, student_id: str):
    """Captura varias imágenes del stream, calcula embedding promedio y lo guarda en el estudiante."""
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'POST required'})
    try:
        if not _HAS_FACE_RECOG:
            return JsonResponse({'status': 'error', 'message': 'face_recognition library not available on server'})
        stream = get_stream()
        # ensure stream running
        stream.start()
        samples = []
        # capture up to 8 frames, sampling a few
        for _ in range(8):
            frame = None
            with stream.lock:
                if stream.frame is not None:
                    frame = stream.frame.copy()
            if frame is None:
                time.sleep(0.1)
                continue
            encs = []
            try:
                encs = stream.compute_face_encodings_from_frame(frame)
            except Exception:
                encs = []
            if encs:
                samples.append(encs[0])
            time.sleep(0.15)

        if not samples:
            return JsonResponse({'status': 'error', 'message': 'No faces detected during enrollment'})

        # promedio de embeddings
        avg = np.mean(np.stack(samples), axis=0)
        data = stream._serialize_encoding(avg)
        # guardar en el student repo via use case
        saved = student_cases.update_facial_encoding(student_id, data)
        if saved:
            # reload known encodings
            try:
                stream.load_known_encodings(student_cases)
            except Exception:
                pass
            return JsonResponse({'status': 'success'})
        return JsonResponse({'status': 'error', 'message': 'Student not found'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)})


@login_required
def recognize(request):
    """Reconoce la persona en el frame actual y retorna student info si reconocido."""
    try:
        if not _HAS_FACE_RECOG:
            return JsonResponse({'status': 'error', 'message': 'face_recognition library not available on server'})
        stream = get_stream()
        with stream.lock:
            frame = None if stream.frame is None else stream.frame.copy()
        if frame is None:
            return JsonResponse({'status': 'error', 'message': 'No frame available'})

        # Ensure known encodings loaded
        stream.load_known_encodings(student_cases)
        sid, dist = stream.recognize_face(frame)
        if sid:
            student = student_repo.find_by_id(sid)
            if student:
                return JsonResponse({'status': 'success', 'student': {'id': student.id, 'student_id': student.student_id, 'first_name': student.first_name, 'last_name': student.last_name}, 'distance': dist})
        return JsonResponse({'status': 'unknown', 'distance': dist})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)})

@login_required
def stop_stream(request):
    """Detiene el stream de video."""
    try:
        stream = get_stream()
        stream.stop()
        return JsonResponse({'status': 'success'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)})

@login_required
def get_frame(request):
    """Obtiene el último frame como base64 para mostrar en img src."""
    try:
        stream = get_stream()
        frame_base64 = stream.get_frame_base64()
        if frame_base64:
            return JsonResponse({'status': 'success', 'frame': frame_base64})
        return JsonResponse({'status': 'error', 'message': 'No frame available'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)})