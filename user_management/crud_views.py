from typing import List, Optional
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from .forms import StudentForm, CourseForm
from .infrastructure.repositories import (
    DjangoStudentRepository, DjangoCourseRepository, DjangoSessionRepository
)
from .application.use_cases import StudentUseCases, CourseUseCases, SessionUseCases


# Instantiate repositories and services (application layer)
student_repo = DjangoStudentRepository()
course_repo = DjangoCourseRepository()
session_repo = DjangoSessionRepository()

student_service = StudentUseCases(student_repo)
course_service = CourseUseCases(course_repo)
session_service = SessionUseCases(session_repo)


def _next_student_id() -> str:
    """Genera un student_id incremental simple (numérico en string)."""
    try:
        students = student_service.get_all_students()
        max_num = 0
        for s in students:
            try:
                n = int(getattr(s, 'student_id', '0'))
                if n > max_num:
                    max_num = n
            except Exception:
                continue
        return str(max_num + 1)
    except Exception:
        return '1'


@login_required
def student_list(request):
    """Lista de estudiantes."""
    students = student_service.get_all_students()
    context = {'students': students, 'title': 'Lista de Estudiantes'}
    return render(request, 'students/student_list.html', context)


@login_required
def student_create(request):
    """Crear estudiante - GET muestra formulario, POST crea y redirige a la lista."""
    courses = course_service.get_all_courses()
    if request.method == 'POST':
        form = StudentForm(request.POST, request.FILES, courses=courses)
        if form.is_valid():
            data = form.cleaned_data
            student_id = _next_student_id()
            try:
                student = student_service.create_student(
                    student_id=student_id,
                    first_name=data['first_name'],
                    last_name=data['last_name'],
                    email=data['email'],
                    course=(data.get('course') or data.get('aula') or '')
                )
                # facial encoding/photo handled elsewhere if needed
                messages.success(request, 'Estudiante creado correctamente')
                return redirect('user_management:student_list')
            except Exception as e:
                messages.error(request, f'No se pudo crear el estudiante: {e}')
        else:
            messages.error(request, 'Corrige los errores del formulario')
    else:
        form = StudentForm(courses=courses)

    return render(request, 'students/student_form.html', {'form': form, 'courses': courses, 'title': 'Matricular Estudiante'})


@login_required
def student_update(request, student_id: str):
    """Editar estudiante - GET muestra formulario con datos iniciales, POST actualiza."""
    student = student_service.get_student_by_id(student_id)
    if not student:
        messages.error(request, 'Estudiante no encontrado')
        return redirect('user_management:student_list')

    courses = course_service.get_all_courses()
    if request.method == 'POST':
        form = StudentForm(request.POST, request.FILES, courses=courses)
        if form.is_valid():
            data = form.cleaned_data
            course_val = data.get('course') or data.get('aula') or ''
            try:
                updated = student_service.update_student(student_id, first_name=data['first_name'], last_name=data['last_name'], email=data['email'], course=course_val)
                if updated:
                    messages.success(request, 'Estudiante actualizado')
                    return redirect('user_management:student_list')
                else:
                    messages.error(request, 'No se pudo actualizar el estudiante')
            except Exception as e:
                messages.error(request, str(e))
        else:
            messages.error(request, 'Corrige los errores del formulario')
    else:
        # Preseleccionar course: form expects course id; student.course may store name
        selected_course_id = ''
        for c in courses:
            if getattr(c, 'name', '') == getattr(student, 'course', ''):
                selected_course_id = getattr(c, 'id', '')
                break
        initial = {
            'first_name': getattr(student, 'first_name', ''),
            'last_name': getattr(student, 'last_name', ''),
            'email': getattr(student, 'email', ''),
            'course': selected_course_id,
        }
        form = StudentForm(initial=initial, courses=courses)

    return render(request, 'students/student_form.html', {'form': form, 'student': student, 'courses': courses, 'title': 'Editar Estudiante'})


@login_required
def student_delete(request, student_id: str):
    """Eliminar estudiante: GET confirmación, POST elimina y redirige."""
    student = student_service.get_student_by_id(student_id)
    if not student:
        messages.error(request, 'Estudiante no encontrado')
        return redirect('user_management:student_list')

    if request.method == 'POST':
        try:
            # repository exposes delete
            deleted = student_service.student_repository.delete(student_id)
            if deleted:
                messages.success(request, 'Estudiante eliminado')
            else:
                messages.error(request, 'No se pudo eliminar el estudiante')
        except Exception as e:
            messages.error(request, str(e))
        return redirect('user_management:student_list')

    return render(request, 'students/student_confirm_delete.html', {'student': student, 'title': 'Confirmar eliminación'})


@login_required
def course_list(request):
    """Lista de cursos."""
    courses = course_service.get_all_courses()
    return render(request, 'courses/course_list.html', {'courses': courses, 'title': 'Cursos'})


@login_required
def course_create(request):
    """Crear curso."""
    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            try:
                course = course_service.create_course(name=data['name'], aula=data['aula'], description=data.get('description',''), instructor=data.get('instructor',''))
                messages.success(request, 'Curso creado correctamente')
                return redirect('user_management:course_list')
            except Exception as e:
                messages.error(request, f'No se pudo crear el curso: {e}')
        else:
            messages.error(request, 'Corrige los errores del formulario')
    else:
        form = CourseForm()

    return render(request, 'courses/course_form.html', {'form': form, 'title': 'Crear Curso'})


@login_required
def course_update(request, course_id: str):
    """Editar curso."""
    course = course_service.get_course_by_id(course_id)
    if not course:
        messages.error(request, 'Curso no encontrado')
        return redirect('user_management:course_list')

    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            try:
                updated = course_service.update_course(course_id, name=data['name'], aula=data['aula'], description=data.get('description',''), instructor=data.get('instructor',''))
                if updated:
                    messages.success(request, 'Curso actualizado')
                    return redirect('user_management:course_list')
                else:
                    messages.error(request, 'No se pudo actualizar el curso')
            except Exception as e:
                messages.error(request, str(e))
        else:
            messages.error(request, 'Corrige los errores del formulario')
    else:
    initial = {'name': getattr(course, 'name', ''), 'aula': getattr(course, 'aula', ''), 'description': getattr(course, 'description', ''), 'instructor': getattr(course, 'instructor', '')}
        form = CourseForm(initial=initial)

    return render(request, 'courses/course_form.html', {'form': form, 'course': course, 'title': 'Editar Curso'})


@login_required
def course_delete(request, course_id: str):
    """Eliminar curso - GET confirm, POST delete."""
    course = course_service.get_course_by_id(course_id)
    if not course:
        messages.error(request, 'Curso no encontrado')
        return redirect('user_management:course_list')

    if request.method == 'POST':
        try:
            deleted = course_service.course_repository.delete(course_id)
            if deleted:
                messages.success(request, 'Curso eliminado')
            else:
                messages.error(request, 'No se pudo eliminar el curso')
        except Exception as e:
            messages.error(request, str(e))
        return redirect('user_management:course_list')

    return render(request, 'courses/course_confirm_delete.html', {'course': course, 'title': 'Confirmar eliminación'})
