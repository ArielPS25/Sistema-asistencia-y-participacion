"""
URLs para Analytics
"""
from django.urls import path
from . import views

app_name = 'analytics'

urlpatterns = [
    # Dashboard de analytics
    path('', views.analytics_dashboard, name='dashboard'),

    # Reportes
    path('reports/', views.reports_list, name='reports_list'),
    path('reports/<uuid:report_id>/', views.report_detail, name='report_detail'),
    path('reports/generate/<uuid:session_id>/', views.generate_report, name='generate_report'),

    # Estadísticas
    path('stats/student/<uuid:student_id>/', views.student_stats, name='student_stats'),
    path('stats/course/<uuid:course_id>/', views.course_stats, name='course_stats'),
    path('stats/session/<uuid:session_id>/', views.session_stats, name='session_stats'),

    # Gráficos
    path('charts/participation/<uuid:session_id>/', views.participation_chart, name='participation_chart'),
    path('charts/attendance/<uuid:session_id>/', views.attendance_chart, name='attendance_chart'),
]
