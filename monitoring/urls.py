"""
URLs para Monitoring
"""
from django.urls import path
from . import views
from .realtime import views as realtime_views

app_name = 'monitoring'

urlpatterns = [
    # Dashboard de monitoreo
    path('', views.monitoring_dashboard, name='dashboard'),

    # Monitoreo en tiempo real con OpenCV
    path('realtime/', realtime_views.realtime_monitor, name='realtime_monitor'),
    path('realtime/start/', realtime_views.start_stream, name='start_stream'),
    path('realtime/stop/', realtime_views.stop_stream, name='stop_stream'),
    path('realtime/frame/', realtime_views.get_frame, name='get_frame'),
    path('realtime/enroll/<uuid:student_id>/', realtime_views.enroll_student, name='realtime_enroll'),
    path('realtime/recognize/', realtime_views.recognize, name='realtime_recognize'),
    
    # Sesiones activas
    path('active/', views.active_sessions, name='active_sessions'),

    # Monitoreo en tiempo real
    path('session/<uuid:session_id>/', views.session_monitoring, name='session_monitoring'),
    path('session/<uuid:session_id>/start/', views.start_monitoring, name='start_monitoring'),
    path('session/<uuid:session_id>/end/', views.end_monitoring, name='end_monitoring'),

    # Estadísticas
    path('session/<uuid:session_id>/stats/', views.session_stats, name='session_stats'),
    # Subir imagen manualmente (para pruebas / administración)
    path('upload_image/', views.upload_recognition_image, name='upload_image'),
]
