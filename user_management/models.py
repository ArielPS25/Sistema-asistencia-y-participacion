"""
Modelos Django para User Management - Infrastructure Layer
Implementa las entidades del dominio usando Django ORM
"""
from django.db import models
from django.core.validators import EmailValidator
import uuid


class Student(models.Model):
    """Modelo Django para Student"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student_id = models.CharField(max_length=20, unique=True, verbose_name="ID Estudiante")
    first_name = models.CharField(max_length=100, verbose_name="Nombre")
    last_name = models.CharField(max_length=100, verbose_name="Apellido")
    email = models.EmailField(unique=True, validators=[EmailValidator()], verbose_name="Email")
    course = models.CharField(max_length=100, verbose_name="Curso")
    facial_encoding = models.BinaryField(null=True, blank=True, verbose_name="Codificación Facial")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Fecha de Actualización")
    
    class Meta:
        verbose_name = "Estudiante"
        verbose_name_plural = "Estudiantes"
        ordering = ['last_name', 'first_name']
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.student_id})"
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"


class Course(models.Model):
    """Modelo Django para Course"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200, verbose_name="Nombre del Curso")
    aula = models.CharField(max_length=20, unique=True, verbose_name="Aula")
    description = models.TextField(blank=True, verbose_name="Descripción")
    instructor = models.CharField(max_length=200, verbose_name="Instructor")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Fecha de Actualización")
    
    class Meta:
        verbose_name = "Curso"
        verbose_name_plural = "Cursos"
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.aula})"


class Session(models.Model):
    """Modelo Django para Session"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, verbose_name="Curso")
    name = models.CharField(max_length=200, verbose_name="Nombre de la Sesión")
    start_time = models.DateTimeField(null=True, blank=True, verbose_name="Hora de Inicio")
    end_time = models.DateTimeField(null=True, blank=True, verbose_name="Hora de Fin")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Fecha de Actualización")
    
    class Meta:
        verbose_name = "Sesión"
        verbose_name_plural = "Sesiones"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} - {self.course.name}"
    
    @property
    def duration_minutes(self):
        """Retorna la duración de la sesión en minutos"""
        if self.start_time and self.end_time:
            delta = self.end_time - self.start_time
            return int(delta.total_seconds() / 60)
        return None
