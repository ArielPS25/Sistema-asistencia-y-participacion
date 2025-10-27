"""
Casos de uso para User Management
Contiene la lógica de aplicación y orquesta las operaciones del dominio
"""
from typing import List, Optional
from datetime import datetime
from ..domain.entities import Student, Course, Session
from ..domain.repositories import StudentRepository, CourseRepository, SessionRepository


class StudentUseCases:
    """Casos de uso para gestión de estudiantes"""
    
    def __init__(self, student_repository: StudentRepository):
        self.student_repository = student_repository
    
    def create_student(self, student_id: str, first_name: str, last_name: str, 
                      email: str, course: str) -> Student:
        """Crea un nuevo estudiante"""
        # Validar que no exista un estudiante con el mismo student_id
        existing_student = self.student_repository.find_by_student_id(student_id)
        if existing_student:
            raise ValueError(f"Ya existe un estudiante con ID: {student_id}")
        
        # Validar que no exista un estudiante con el mismo email
        existing_email = self.student_repository.find_by_email(email)
        if existing_email:
            raise ValueError(f"Ya existe un estudiante con email: {email}")
        
        student = Student(
            student_id=student_id,
            first_name=first_name,
            last_name=last_name,
            email=email,
            course=course
        )
        
        return self.student_repository.save(student)
    
    def update_student(self, student_id: str, **kwargs) -> Optional[Student]:
        """Actualiza un estudiante existente"""
        student = self.student_repository.find_by_id(student_id)
        if not student:
            return None
        
        # Actualizar campos permitidos
        for field, value in kwargs.items():
            if hasattr(student, field):
                setattr(student, field, value)
        
        return self.student_repository.save(student)
    
    def get_student_by_id(self, student_id: str) -> Optional[Student]:
        """Obtiene un estudiante por ID"""
        return self.student_repository.find_by_id(student_id)
    
    def get_all_students(self) -> List[Student]:
        """Obtiene todos los estudiantes"""
        return self.student_repository.find_all()
    
    def get_active_students(self) -> List[Student]:
        """Obtiene todos los estudiantes activos"""
        return self.student_repository.find_active()
    
    def deactivate_student(self, student_id: str) -> bool:
        """Desactiva un estudiante"""
        student = self.student_repository.find_by_id(student_id)
        if not student:
            return False
        
        student.deactivate()
        self.student_repository.save(student)
        return True
    
    def update_facial_encoding(self, student_id: str, encoding: bytes) -> bool:
        """Actualiza la codificación facial de un estudiante"""
        student = self.student_repository.find_by_id(student_id)
        if not student:
            return False
        
        student.update_facial_encoding(encoding)
        self.student_repository.save(student)
        return True


class CourseUseCases:
    """Casos de uso para gestión de cursos"""
    
    def __init__(self, course_repository: CourseRepository):
        self.course_repository = course_repository
    
    def create_course(self, name: str, aula: str, description: str, instructor: str) -> Course:
        """Crea un nuevo curso"""
        # Validar que no exista un curso con el mismo código
        existing_course = None
        try:
            existing_course = self.course_repository.find_by_aula(aula)
        except Exception:
            existing_course = None
        if existing_course:
            raise ValueError(f"Ya existe un curso con aula: {aula}")
        
        course = Course(
            name=name,
            aula=aula,
            description=description,
            instructor=instructor
        )
        
        return self.course_repository.save(course)
    
    def update_course(self, course_id: str, **kwargs) -> Optional[Course]:
        """Actualiza un curso existente"""
        course = self.course_repository.find_by_id(course_id)
        if not course:
            return None
        
        # Actualizar campos permitidos
        for field, value in kwargs.items():
                if hasattr(course, field):
                    setattr(course, field, value)
        
        return self.course_repository.save(course)
    
    def get_course_by_id(self, course_id: str) -> Optional[Course]:
        """Obtiene un curso por ID"""
        return self.course_repository.find_by_id(course_id)
    
    def get_all_courses(self) -> List[Course]:
        """Obtiene todos los cursos"""
        return self.course_repository.find_all()
    
    def get_active_courses(self) -> List[Course]:
        """Obtiene todos los cursos activos"""
        return self.course_repository.find_active()


class SessionUseCases:
    """Casos de uso para gestión de sesiones"""
    
    def __init__(self, session_repository: SessionRepository):
        self.session_repository = session_repository
    
    def create_session(self, course_id: str, name: str, start_time: Optional[datetime] = None, end_time: Optional[datetime] = None) -> Session:
        """Crea una nueva sesión. start_time/end_time opcionales."""
        # Verificar que no haya otra sesión activa
        active_session = self.session_repository.find_active_session()
        if active_session:
            raise ValueError("Ya existe una sesión activa. Debe finalizar antes de crear una nueva.")

        session = Session(
            course_id=course_id,
            name=name,
            start_time=start_time,
            end_time=end_time
        )

        return self.session_repository.save(session)
    
    def start_session(self, session_id: str) -> bool:
        """Inicia una sesión"""
        # Verificar que no haya otra sesión activa
        active_session = self.session_repository.find_active_session()
        if active_session and active_session.id != session_id:
            raise ValueError("Ya existe una sesión activa. Debe finalizar antes de iniciar otra.")
        
        session = self.session_repository.find_by_id(session_id)
        if not session:
            return False
        
        session.start_session()
        self.session_repository.save(session)
        return True
    
    def end_session(self, session_id: str) -> bool:
        """Finaliza una sesión"""
        session = self.session_repository.find_by_id(session_id)
        if not session:
            return False
        
        session.end_session()
        self.session_repository.save(session)
        return True
    
    def get_active_session(self) -> Optional[Session]:
        """Obtiene la sesión activa actual"""
        return self.session_repository.find_active_session()
    
    def get_session_by_id(self, session_id: str) -> Optional[Session]:
        """Obtiene una sesión por ID"""
        return self.session_repository.find_by_id(session_id)
    
    def get_sessions_by_course(self, course_id: str) -> List[Session]:
        """Obtiene todas las sesiones de un curso"""
        return self.session_repository.find_by_course_id(course_id)
    
    def get_all_sessions(self) -> List[Session]:
        """Obtiene todas las sesiones"""
        return self.session_repository.find_all()
