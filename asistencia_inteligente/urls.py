"""
URL configuration for asistencia_inteligente project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),

    # Aplicaciones del Sistema
    path('', include('user_management.urls')),
    path('monitoring/', include('monitoring.urls')),
    path('analytics/', include('analytics.urls')),

    # API REST (futuro)
    # path('api/', include('api.urls')),
]

# Servir archivos estáticos en desarrollo
if settings.DEBUG:
    # Si STATICFILES_DIRS es una lista, usar el primer directorio como document_root
    static_root = None
    if hasattr(settings, 'STATICFILES_DIRS') and settings.STATICFILES_DIRS:
        try:
            static_root = settings.STATICFILES_DIRS[0]
        except Exception:
            static_root = None

    if static_root:
        urlpatterns += static(settings.STATIC_URL, document_root=static_root)

    # Servir media files en desarrollo
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
