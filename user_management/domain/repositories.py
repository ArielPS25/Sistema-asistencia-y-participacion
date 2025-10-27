"""
Interfaces de repositorios para User Management
Define contratos que deben implementar las capas de infraestructura
"""
from abc import ABC, abstractmethod
from typing import List, Optional
from .entities import Student, Course, Session


class StudentRepository(ABC):
    """Interface para el repositorio de estudiantes"""
    
    @abstractmethod
    def save(self, student: Student) -> Student:
        """Guarda un estudiante"""
        pass
    
    @abstractmethod
    def find_by_id(self, student_id: str) -> Optional[Student]:
        """Busca un estudiante por ID"""
        pass
    
    @abstractmethod
    def find_by_student_id(self, student_id: str) -> Optional[Student]:
        """Busca un estudiante por student_id"""
        pass
    
    @abstractmethod
    def find_by_email(self, email: str) -> Optional[Student]:
        """Busca un estudiante por email"""
        pass
    
    @abstractmethod
    def find_all(self) -> List[Student]:
        """Retorna todos los estudiantes"""
        pass
    
    @abstractmethod
    def find_active(self) -> List[Student]:
        """Retorna todos los estudiantes activos"""
        pass
    
    @abstractmethod
    def delete(self, student_id: str) -> bool:
        """Elimina un estudiante"""
        pass


class CourseRepository(ABC):
    """Interface para el repositorio de cursos"""
    
    @abstractmethod
    def save(self, course: Course) -> Course:
        """Guarda un curso"""
        pass
    
    @abstractmethod
    def find_by_id(self, course_id: str) -> Optional[Course]:
        """Busca un curso por ID"""
        pass
    
    @abstractmethod
    def find_by_aula(self, aula: str) -> Optional[Course]:
        """Busca un curso por aula"""
        pass
    
    @abstractmethod
    def find_all(self) -> List[Course]:
        """Retorna todos los cursos"""
        pass
    
    @abstractmethod
    def find_active(self) -> List[Course]:
        """Retorna todos los cursos activos"""
        pass
    
    @abstractmethod
    def delete(self, course_id: str) -> bool:
        """Elimina un curso"""
        pass


class SessionRepository(ABC):
    """Interface para el repositorio de sesiones"""
    
    @abstractmethod
    def save(self, session: Session) -> Session:
        """Guarda una sesión"""
        pass
    
    @abstractmethod
    def find_by_id(self, session_id: str) -> Optional[Session]:
        """Busca una sesión por ID"""
        pass
    
    @abstractmethod
    def find_by_course_id(self, course_id: str) -> List[Session]:
        """Busca sesiones por curso"""
        pass
    
    @abstractmethod
    def find_active_session(self) -> Optional[Session]:
        """Busca la sesión activa actual"""
        pass
    
    @abstractmethod
    def find_all(self) -> List[Session]:
        """Retorna todas las sesiones"""
        pass
    
    @abstractmethod
    def delete(self, session_id: str) -> bool:
        """Elimina una sesión"""
        pass
