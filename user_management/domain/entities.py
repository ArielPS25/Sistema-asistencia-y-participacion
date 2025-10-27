"""
Entidades del dominio para User Management
Contiene la lógica de negocio pura sin dependencias externas
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional
import uuid


@dataclass
class Student:
    """Entidad Student - Representa un estudiante en el sistema"""
    id: Optional[str] = None
    student_id: str = ""
    first_name: str = ""
    last_name: str = ""
    email: str = ""
    course: str = ""
    facial_encoding: Optional[bytes] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def __post_init__(self):
        if self.id is None:
            self.id = str(uuid.uuid4())
        if self.created_at is None:
            self.created_at = datetime.now()
        self.updated_at = datetime.now()
    
    @property
    def full_name(self) -> str:
        """Retorna el nombre completo del estudiante"""
        return f"{self.first_name} {self.last_name}"
    
    def update_facial_encoding(self, encoding: bytes) -> None:
        """Actualiza la codificación facial del estudiante"""
        self.facial_encoding = encoding
        self.updated_at = datetime.now()
    
    # Note: 'is_active' removed intentionally from domain entity. Use other
    # mechanisms if you need to mark records instead of keeping a boolean here.


@dataclass
class Course:
    """Entidad Course - Representa un curso en el sistema"""
    id: Optional[str] = None
    name: str = ""
    aula: str = ""
    description: str = ""
    instructor: str = ""
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def __post_init__(self):
        if self.id is None:
            self.id = str(uuid.uuid4())
        if self.created_at is None:
            self.created_at = datetime.now()
        self.updated_at = datetime.now()


@dataclass
class Session:
    """Entidad Session - Representa una sesión de clase"""
    id: Optional[str] = None
    course_id: str = ""
    name: str = ""
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def __post_init__(self):
        if self.id is None:
            self.id = str(uuid.uuid4())
        if self.created_at is None:
            self.created_at = datetime.now()
        self.updated_at = datetime.now()
    
    def start_session(self) -> None:
        """Inicia la sesión"""
        self.start_time = datetime.now()
        self.updated_at = datetime.now()
    
    def end_session(self) -> None:
        """Finaliza la sesión"""
        self.end_time = datetime.now()
        self.updated_at = datetime.now()
    
    @property
    def duration_minutes(self) -> Optional[int]:
        """Retorna la duración de la sesión en minutos"""
        if self.start_time and self.end_time:
            delta = self.end_time - self.start_time
            return int(delta.total_seconds() / 60)
        return None
