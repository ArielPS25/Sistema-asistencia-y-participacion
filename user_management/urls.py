"""
URLs para User Management
"""
from django.urls import path
from . import views

app_name = 'user_management'

urlpatterns = [
    # Authentication
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Página principal
    path('', views.index, name='index'),
    path('home/', views.home, name='home'),
    path('management/', views.management_home, name='management_home'),

    # Dev helpers (local testing only)
    path('dev-login/', views.dev_login, name='dev_login'),
    path('enter/', views.force_enter, name='force_enter'),

    # Estudiantes
    path('students/', views.student_list, name='student_list'),
    path('students/create/', views.student_create, name='student_create'),
    path('students/<uuid:student_id>/edit/', views.student_edit, name='student_edit'),
    path('students/<uuid:student_id>/delete/', views.student_delete, name='student_delete'),
    path('students/<uuid:student_id>/', views.student_detail, name='student_detail'),

    # Cursos
    path('courses/', views.course_list, name='course_list'),
    path('courses/create/', views.course_create, name='course_create'),
    path('courses/<uuid:course_id>/edit/', views.course_edit, name='course_edit'),
    path('courses/<uuid:course_id>/delete/', views.course_delete, name='course_delete'),
    path('courses/<uuid:course_id>/', views.course_detail, name='course_detail'),

    # Sesiones
    path('sessions/', views.session_list, name='session_list'),
    path('sessions/<uuid:session_id>/', views.session_detail, name='session_detail'),
    path('sessions/<uuid:session_id>/start/', views.start_session, name='start_session'),
    path('sessions/<uuid:session_id>/end/', views.end_session, name='end_session'),
]
