"""
Views para User Management - Presentation Layer
Implementa las vistas web usando los casos de uso de la capa de aplicación
"""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.urls import reverse
from django.conf import settings
from django.contrib.auth.models import User
from .infrastructure.repositories import (
    DjangoStudentRepository, DjangoCourseRepository, DjangoSessionRepository
)
from .application.use_cases import StudentUseCases, CourseUseCases, SessionUseCases
from .forms import StudentForm, CourseForm
from .domain.entities import Session as SessionEntity


# Inicializar repositorios y casos de uso
student_repository = DjangoStudentRepository()
course_repository = DjangoCourseRepository()
session_repository = DjangoSessionRepository()

student_cases = StudentUseCases(student_repository)
course_cases = CourseUseCases(course_repository)
session_cases = SessionUseCases(session_repository)


def index(request):
    """Página principal - muestra login si no autenticado, redirige a home si autenticado"""
    # Mostrar siempre la página principal (landing). No redirigimos automáticamente
    # a /home/ para que el usuario vea primero el menú principal y luego inicie sesión.

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Bienvenido, {user.username}!')
            return redirect('user_management:home')
        else:
            messages.error(request, 'Credenciales inválidas')
    else:
        form = AuthenticationForm()

    context = {
        'title': 'Sistema de Asistencia Inteligente',
        'form': form,
    }
    return render(request, 'user_management/index.html', context)


@login_required
def home(request):
    """Página principal del sistema"""
    context = {
        'title': 'Sistema de Asistencia Inteligente',
        'active_students': len(student_cases.get_active_students()),
        'total_courses': len(course_cases.get_all_courses()),
        # session_cases.get_active_session() returns the active session or None
        'active_sessions': 1 if session_cases.get_active_session() else 0,
    }
    return render(request, 'user_management/home.html', context)


@login_required
def management_home(request):
    """Landing de Gestión de Usuarios con opciones: Ver estudiantes, Ver curso, Administración"""
    return render(request, 'user_management/management_home.html', {'title': 'Gestión de Usuarios'})


@login_required
def student_list(request):
    """Lista de estudiantes"""
    students = student_cases.get_all_students()
    # Resolver aula a partir de los cursos registrados para mostrar en la tabla
    courses = course_cases.get_all_courses()
    name_to_code = {getattr(c, 'name', ''): getattr(c, 'aula', '') for c in courses}

    rows = []
    for s in students:
        aula = name_to_code.get(getattr(s, 'course', ''), '')
        rows.append({
            'id': getattr(s, 'id', ''),
            'student_id': getattr(s, 'student_id', ''),
            'first_name': getattr(s, 'first_name', ''),
            'last_name': getattr(s, 'last_name', ''),
            'course': getattr(s, 'course', ''),
            'aula': aula,
            'email': getattr(s, 'email', ''),
        })

    context = {
        'title': 'Estudiantes',
        'rows': rows,
    }
    return render(request, 'user_management/student_list.html', context)


@login_required
def student_create(request):
    """Formulario de matriculación de estudiante (GET/POST)"""
    courses = course_cases.get_all_courses()
    if request.method == 'POST':
        form = StudentForm(request.POST, request.FILES, courses=courses)
        if form.is_valid():
            data = form.cleaned_data
            # generar student_id incremental
            try:
                existing = student_cases.get_all_students()
                max_num = 0
                for s in existing:
                    try:
                        n = int(s.student_id)
                        if n > max_num:
                            max_num = n
                    except Exception:
                        continue
                student_id = str(max_num + 1)
            except Exception:
                student_id = '1'

            # obtener course name si escogido
            course_val = data.get('course') or data.get('aula')
            if course_val:
                try:
                    found = course_cases.get_course_by_id(str(course_val))
                    if found and getattr(found, 'name', None):
                        course_val = found.name
                except Exception:
                    pass

            new_student = student_cases.create_student(
                student_id=student_id,
                first_name=data['first_name'],
                last_name=data['last_name'],
                email=data['email'],
                course=course_val or ''
            )

            # manejar foto/embedding
            photo_file = request.FILES.get('photo')
            embedding = data.get('embedding')
            try:
                if photo_file:
                    student_cases.update_facial_encoding(str(new_student.id), photo_file.read())
                elif embedding:
                    student_cases.update_facial_encoding(str(new_student.id), embedding.encode('utf-8'))
            except Exception as e:
                messages.warning(request, f'Estudiante creado, pero no se pudo guardar la codificación facial: {e}')

            messages.success(request, f'Estudiante {new_student.first_name} {new_student.last_name} matriculado correctamente')
            return redirect('user_management:student_list')
        else:
            messages.error(request, 'Corrige los errores en el formulario')
    else:
        form = StudentForm(courses=courses)

    return render(request, 'user_management/student_create.html', {'form': form, 'courses': courses})


@login_required
def student_detail(request, student_id):
    """Detalle de un estudiante"""
    student = student_cases.get_student_by_id(str(student_id))
    if not student:
        messages.error(request, 'Estudiante no encontrado')
        return redirect('user_management:student_list')

    context = {
        'title': f'Estudiante: {student.full_name}',
        'student': student,
    }
    return render(request, 'user_management/student_detail.html', context)


@login_required
def student_edit(request, student_id):
    """Editar estudiante"""
    student = student_cases.get_student_by_id(str(student_id))
    if not student:
        messages.error(request, 'Estudiante no encontrado')
        return redirect('user_management:student_list')

    courses = course_cases.get_all_courses()
    if request.method == 'POST':
        form = StudentForm(request.POST, request.FILES, courses=courses)
        if form.is_valid():
            data = form.cleaned_data
            course_val = data.get('course') or data.get('aula')
            try:
                found = course_cases.get_course_by_id(str(course_val))
                if found and getattr(found, 'name', None):
                    course_val = found.name
            except Exception:
                pass
            try:
                student_cases.update_student(str(student.id), first_name=data['first_name'], last_name=data['last_name'], email=data['email'], course=course_val)
                messages.success(request, 'Estudiante actualizado')
                return redirect('user_management:student_list')
            except Exception as e:
                messages.error(request, str(e))
    else:
        # Try to find the course entity by name to pre-select its id in the form
        selected_course_id = ''
        try:
            # student.course stores the course name in our model; attempt to resolve
            for c in courses:
                if getattr(c, 'name', '') == student.course:
                    selected_course_id = getattr(c, 'id', '')
                    break
        except Exception:
            selected_course_id = ''

        initial = {'first_name': student.first_name, 'last_name': student.last_name, 'email': student.email, 'course': selected_course_id}
        form = StudentForm(initial=initial, courses=courses)

    return render(request, 'user_management/student_edit.html', {'form': form, 'student': student, 'courses': courses})


@login_required
def student_delete(request, student_id):
    """Eliminar estudiante"""
    if request.method == 'POST':
        try:
            success = student_cases.student_repository.delete(str(student_id))
            if success:
                messages.success(request, 'Estudiante eliminado')
            else:
                messages.error(request, 'No se pudo eliminar el estudiante')
        except Exception as e:
            messages.error(request, str(e))
    return redirect('user_management:student_list')


@login_required
def course_list(request):
    """Lista de cursos: construye filas por curso/sesión para mostrar en tabla"""
    try:
        courses = course_cases.get_all_courses()

        # Construir filas: cada fila corresponde a una combinación curso + sesión
        rows = []
        for course in courses:
            # Obtener sesiones asociadas al curso
            sessions = session_cases.get_sessions_by_course(str(getattr(course, 'id', '')))
            if sessions:
                for s in sessions:
                    # Formatear horario si existen start/end
                    horario = ''
                    start = getattr(s, 'start_time', None)
                    end = getattr(s, 'end_time', None)
                    if start and end:
                        try:
                            horario = f"{start.strftime('%H:%M')} - {end.strftime('%H:%M')}"
                        except Exception:
                            horario = ''
                    # Añadir fila para cada sesión (incluso si el formateo de horario falla)
                    rows.append({
                        'course_id': getattr(course, 'id', ''),
                        'name': getattr(course, 'name', ''),
                        'aula': getattr(course, 'aula', ''),
                        'session': getattr(s, 'name', ''),
                        'professor': getattr(course, 'instructor', ''),
                        'horario': horario,
                    })
            else:
                rows.append({
                    'course_id': getattr(course, 'id', ''),
                    'name': getattr(course, 'name', ''),
                    'aula': getattr(course, 'aula', ''),
                    'session': '',
                    'professor': getattr(course, 'instructor', ''),
                    'horario': '',
                })

    except Exception as e:
        messages.error(request, f'Error al cargar cursos: {e}')
        rows = []

    context = {
        'title': 'Cursos',
        'rows': rows,
    }
    return render(request, 'user_management/course_list.html', context)


@login_required
def course_create(request):
    """Crear / registrar un nuevo curso (formulario GET/POST)"""
    try:
        if request.method == 'POST':
            # Debug: confirm POST received and show POST keys
            try:
                print('course_create: received POST with keys:', list(request.POST.keys()))
            except Exception:
                pass
            form = CourseForm(request.POST)
            if form.is_valid():
                data = form.cleaned_data
                try:
                    print('course_create: form is valid, cleaned_data:', data)
                except Exception:
                    pass
                try:
                    # Check for duplicate aula and return friendly error
                    existing = course_cases.get_all_courses()
                    conflict = None
                    for c in existing:
                        if getattr(c, 'aula', None) == data.get('aula'):
                            conflict = c
                            break
                    if conflict:
                        messages.error(request, f'Ya existe un curso con aula: {data.get("aula")}')
                        # re-render form with errors
                        return render(request, 'user_management/course_create.html', {'form': form})

                    new_course = course_cases.create_course(name=data['name'], aula=data.get('aula'), description=data['description'], instructor=data['instructor'])
                    # crear sesión opcional
                    session_num = data.get('session')
                    schedule = data.get('schedule')
                    if session_num:
                        start_time = None
                        end_time = None
                        if schedule and '-' in schedule:
                            try:
                                parts = schedule.split('-')
                                start_str = parts[0].strip()
                                end_str = parts[1].strip()
                                from datetime import datetime
                                today = datetime.now().date()
                                start_time = datetime.strptime(f"{today} {start_str}", "%Y-%m-%d %H:%M")
                                end_time = datetime.strptime(f"{today} {end_str}", "%Y-%m-%d %H:%M")
                            except Exception:
                                start_time = None
                                end_time = None
                        try:
                            session_cases.create_session(course_id=str(new_course.id), name=f"Sesión {session_num}", start_time=start_time, end_time=end_time)
                        except Exception:
                            messages.warning(request, 'Curso creado, pero no se pudo crear la sesión asociada')
                    messages.success(request, f'Curso "{new_course.name}" creado correctamente')
                    return redirect('user_management:course_list')
                except Exception as e:
                    import traceback
                    tb = traceback.format_exc()
                    # Provide debug info for why creation failed
                    messages.error(request, f'Error creando curso: {e}')
                    # Attach form data for debugging
                    messages.error(request, f'Datos enviados: name={data.get("name")}, aula={data.get("aula")}, instructor={data.get("instructor")}')
                    # Include traceback (trim if very long)
                    try:
                        short_tb = '\n'.join(tb.splitlines()[-10:])
                        messages.error(request, f'Traceback (últimas líneas): {short_tb}')
                    except Exception:
                        pass
                    # Also print to server console for easier inspection
                    try:
                        print(tb)
                    except Exception:
                        pass
            else:
                # Show form errors to user for debugging
                messages.error(request, 'Corrige los errores en el formulario')
                try:
                    # Print and message form errors for debugging
                    try:
                        print('course_create: form errors:', form.errors.as_json())
                    except Exception:
                        print('course_create: form errors (repr):', repr(form.errors))
                    messages.error(request, f'Errores de validación: {form.errors.as_json()}')
                except Exception:
                    pass
        else:
            form = CourseForm()

    except Exception as e:
        messages.error(request, f'Error inesperado en creación de curso: {e}')
        form = CourseForm()

    return render(request, 'user_management/course_create.html', {'form': form})


@login_required
def course_detail(request, course_id):
    """Detalle de un curso"""
    course = course_cases.get_course_by_id(str(course_id))
    if not course:
        messages.error(request, 'Curso no encontrado')
        return redirect('user_management:course_list')

    sessions = session_cases.get_sessions_by_course(str(course_id))
    context = {
        'title': f'Curso: {course.name}',
        'course': course,
        'sessions': sessions,
    }
    return render(request, 'user_management/course_detail.html', context)


@login_required
def course_edit(request, course_id):
    """Editar curso"""
    course = course_cases.get_course_by_id(str(course_id))
    if not course:
        messages.error(request, 'Curso no encontrado')
        return redirect('user_management:course_list')

    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            try:
                course_cases.update_course(str(course.id), name=data['name'], aula=data.get('aula'), description=data['description'], instructor=data['instructor'])
                # Handle session/schedule: update or create first session for this course
                session_num = data.get('session')
                schedule = data.get('schedule')
                start_time = None
                end_time = None
                if schedule:
                    # tolerant parsing: accept 'HH:MM - HH:MM' or 'HH:MM-HH:MM'
                    try:
                        parts = schedule.replace('\u2013', '-').replace('\u2014', '-').split('-')
                        if len(parts) >= 2:
                            start_str = parts[0].strip()
                            end_str = parts[1].strip()
                            from datetime import datetime
                            today = datetime.now().date()
                            start_time = datetime.strptime(f"{today} {start_str}", "%Y-%m-%d %H:%M")
                            end_time = datetime.strptime(f"{today} {end_str}", "%Y-%m-%d %H:%M")
                    except Exception:
                        start_time = None
                        end_time = None

                try:
                    existing_sessions = session_cases.get_sessions_by_course(str(course.id))
                    if existing_sessions:
                        s = existing_sessions[0]
                        # update times if parsed by creating/updating an entity and saving via repository
                        try:
                            updated_session = SessionEntity(
                                id=getattr(s, 'id', None),
                                course_id=str(course.id),
                                name=f"Sesión {session_num or getattr(s, 'name', '')}" if session_num else getattr(s, 'name', ''),
                                start_time=start_time or getattr(s, 'start_time', None),
                                end_time=end_time or getattr(s, 'end_time', None)
                            )
                            saved = session_cases.session_repository.save(updated_session)
                            if saved:
                                messages.success(request, 'Horario de la sesión actualizado')
                        except Exception:
                            # best-effort fallback: try to mutate and save existing
                            try:
                                if start_time and end_time:
                                    s.start_time = start_time
                                    s.end_time = end_time
                                if session_num:
                                    s.name = f"Sesión {session_num}"
                                saved2 = session_cases.session_repository.save(s)
                                if saved2:
                                    messages.success(request, 'Horario de la sesión actualizado')
                            except Exception:
                                pass
                    else:
                        # create a new session (use 1 if session_num missing)
                        name = f"Sesión {session_num or 1}"
                        try:
                            new_s = session_cases.create_session(course_id=str(course.id), name=name, start_time=start_time, end_time=end_time)
                            if new_s:
                                messages.success(request, 'Sesión creada y horario guardado')
                        except Exception:
                            # ignore session creation failures to not block course update
                            pass
                except Exception:
                    pass
                messages.success(request, 'Curso actualizado')
                return redirect('user_management:course_list')
            except Exception as e:
                messages.error(request, str(e))
        else:
            messages.error(request, 'Corrige los errores en el formulario')
    else:
        # Prepare initial data for form, including schedule inferred from the first session (if any)
        initial = {'name': course.name, 'aula': course.aula, 'description': course.description, 'instructor': course.instructor}
        try:
            sessions = session_cases.get_sessions_by_course(str(course.id))
            if sessions:
                s = sessions[0]
                start = getattr(s, 'start_time', None)
                end = getattr(s, 'end_time', None)
                if start and end:
                    try:
                        initial_schedule = f"{start.strftime('%H:%M')} - {end.strftime('%H:%M')}"
                        initial['schedule'] = initial_schedule
                    except Exception:
                        # leave schedule unset if formatting fails
                        pass
        except Exception:
            pass
        form = CourseForm(initial=initial)

    return render(request, 'user_management/course_edit.html', {'form': form, 'course': course})


@login_required
def course_delete(request, course_id):
    """Eliminar curso"""
    if request.method == 'POST':
        try:
            success = course_cases.course_repository.delete(str(course_id))
            if success:
                messages.success(request, 'Curso eliminado')
            else:
                messages.error(request, 'No se pudo eliminar el curso')
        except Exception as e:
            messages.error(request, str(e))
    return redirect('user_management:course_list')


@login_required
def session_list(request):
    """Lista de sesiones"""
    sessions = session_cases.get_all_sessions()
    context = {
        'title': 'Sesiones',
        'sessions': sessions,
    }
    return render(request, 'user_management/session_list.html', context)


@login_required
def session_detail(request, session_id):
    """Detalle de una sesión"""
    session = session_cases.get_session_by_id(str(session_id))
    if not session:
        messages.error(request, 'Sesión no encontrada')
        return redirect('user_management:session_list')

    course = course_cases.get_course_by_id(session.course_id)
    context = {
        'title': f'Sesión: {session.name}',
        'session': session,
        'course': course,
    }
    return render(request, 'user_management/session_detail.html', context)


@login_required
def start_session(request, session_id):
    """Iniciar una sesión"""
    if request.method == 'POST':
        try:
            success = session_cases.start_session(str(session_id))
            if success:
                messages.success(request, 'Sesión iniciada correctamente')
            else:
                messages.error(request, 'No se pudo iniciar la sesión')
        except ValueError as e:
            messages.error(request, str(e))

    return redirect('user_management:session_detail', session_id=session_id)


@login_required
def end_session(request, session_id):
    """Finalizar una sesión"""
    if request.method == 'POST':
        try:
            success = session_cases.end_session(str(session_id))
            if success:
                messages.success(request, 'Sesión finalizada correctamente')
            else:
                messages.error(request, 'No se pudo finalizar la sesión')
        except ValueError as e:
            messages.error(request, str(e))

    return redirect('user_management:session_detail', session_id=session_id)


def login_view(request):
    """Vista de login para administradores"""
    # If in DEBUG, ensure a dev admin user exists (do not auto-login)
    if settings.DEBUG and request.method == 'GET':
        User.objects.get_or_create(username='admin', defaults={
            'is_staff': True,
            'is_superuser': True,
            'email': 'admin@example.com'
        })

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Bienvenido, {user.username}!')
            return redirect('user_management:home')
        else:
            messages.error(request, 'Credenciales inválidas')
    else:
        form = AuthenticationForm()

    context = {
        'title': 'Iniciar Sesión',
        'form': form,
        'debug': settings.DEBUG,
    }
    return render(request, 'user_management/login.html', context)


def dev_login(request):
    """Dev helper: crea y loguea el usuario admin/123 y redirige a home.

    WARNING: This endpoint is only intended for local development and testing.
    Remove it before deploying to production.
    """
    # Crear usuario admin si no existe
    user_obj, created = User.objects.get_or_create(username='admin')
    if created:
        user_obj.set_password('123')
        user_obj.is_staff = True
        user_obj.is_superuser = True
        user_obj.save()

    # Autenticar y loguear
    user = authenticate(request, username='admin', password='123')
    if user is not None:
        login(request, user)
        messages.success(request, 'Sesión iniciada automáticamente como admin (dev)')
        return redirect('user_management:home')
    else:
        messages.error(request, 'No se pudo autenticar admin automáticamente')
        return redirect('user_management:login')


def force_enter(request):
    """Dev helper: muestra la página principal sin requerir autenticación.

    Uso: visitar /enter/ para ver el home con las 3 opciones.
    Quitar antes de pasar a producción.
    """
    context = {
        'title': 'Sistema de Asistencia Inteligente',
        'active_students': len(student_cases.get_active_students()),
        'total_courses': len(course_cases.get_all_courses()),
        'active_sessions': 1 if session_cases.get_active_session() else 0,
    }
    return render(request, 'user_management/home.html', context)



def logout_view(request):
    """Vista de logout"""
    logout(request)
    messages.info(request, 'Has cerrado sesión correctamente')
    return redirect('user_management:login')
