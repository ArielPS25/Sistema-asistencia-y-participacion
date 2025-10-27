"""
Implementaciones concretas de repositorios usando Django ORM
Infrastructure Layer - Adaptadores para persistencia
"""
from typing import List, Optional
from ..domain.entities import Student as StudentEntity, Course as CourseEntity, Session as SessionEntity
from ..domain.repositories import StudentRepository, CourseRepository, SessionRepository
from ..models import Student as StudentModel, Course as CourseModel, Session as SessionModel
from datetime import datetime


class DjangoStudentRepository(StudentRepository):
    """Implementación del repositorio de estudiantes usando Django ORM"""
    
    def _model_to_entity(self, model: StudentModel) -> StudentEntity:
        """Convierte un modelo Django a entidad del dominio"""
        return StudentEntity(
            id=str(model.id),
            student_id=model.student_id,
            first_name=model.first_name,
            last_name=model.last_name,
            email=model.email,
            course=model.course,
            facial_encoding=model.facial_encoding,
            created_at=model.created_at,
            updated_at=model.updated_at
        )
    
    def _entity_to_model(self, entity: StudentEntity, model: Optional[StudentModel] = None) -> StudentModel:
        """Convierte una entidad del dominio a modelo Django"""
        if model is None:
            model = StudentModel()
        
        if entity.id:
            model.id = entity.id
        model.student_id = entity.student_id
        model.first_name = entity.first_name
        model.last_name = entity.last_name
        model.email = entity.email
        model.course = entity.course
        model.facial_encoding = entity.facial_encoding
        # entity no longer holds is_active; do not set model.is_active here
        
        return model
    
    def save(self, student: StudentEntity) -> StudentEntity:
        """Guarda un estudiante"""
        try:
            if student.id:
                model = StudentModel.objects.get(id=student.id)
                model = self._entity_to_model(student, model)
            else:
                model = self._entity_to_model(student)
            
            model.save()
            return self._model_to_entity(model)
        except StudentModel.DoesNotExist:
            model = self._entity_to_model(student)
            model.save()
            return self._model_to_entity(model)
    
    def find_by_id(self, student_id: str) -> Optional[StudentEntity]:
        """Busca un estudiante por ID"""
        try:
            model = StudentModel.objects.get(id=student_id)
            return self._model_to_entity(model)
        except StudentModel.DoesNotExist:
            return None
    
    def find_by_student_id(self, student_id: str) -> Optional[StudentEntity]:
        """Busca un estudiante por student_id"""
        try:
            model = StudentModel.objects.get(student_id=student_id)
            return self._model_to_entity(model)
        except StudentModel.DoesNotExist:
            return None
    
    def find_by_email(self, email: str) -> Optional[StudentEntity]:
        """Busca un estudiante por email"""
        try:
            model = StudentModel.objects.get(email=email)
            return self._model_to_entity(model)
        except StudentModel.DoesNotExist:
            return None
    
    def find_all(self) -> List[StudentEntity]:
        """Retorna todos los estudiantes"""
        models = StudentModel.objects.all()
        return [self._model_to_entity(model) for model in models]
    
    def find_active(self) -> List[StudentEntity]:
        """Retorna todos los estudiantes activos"""
        # 'is_active' removed from domain; return all students
        return self.find_all()
    
    def delete(self, student_id: str) -> bool:
        """Elimina un estudiante"""
        try:
            StudentModel.objects.get(id=student_id).delete()
            return True
        except StudentModel.DoesNotExist:
            return False


class DjangoCourseRepository(CourseRepository):
    """Implementación del repositorio de cursos usando Django ORM"""
    
    def _model_to_entity(self, model: CourseModel) -> CourseEntity:
        """Convierte un modelo Django a entidad del dominio"""
        return CourseEntity(
            id=str(model.id),
            name=model.name,
            aula=model.aula,
            description=model.description,
            instructor=model.instructor,
            created_at=model.created_at,
            updated_at=model.updated_at
        )
    
    def _entity_to_model(self, entity: CourseEntity, model: Optional[CourseModel] = None) -> CourseModel:
        """Convierte una entidad del dominio a modelo Django"""
        if model is None:
            model = CourseModel()
        
        if entity.id:
            model.id = entity.id
        model.name = entity.name
        model.aula = entity.aula
        model.description = entity.description
        model.instructor = entity.instructor
        # entity no longer holds is_active; do not set model.is_active here
        
        return model
    
    def save(self, course: CourseEntity) -> CourseEntity:
        """Guarda un curso"""
        try:
            if course.id:
                model = CourseModel.objects.get(id=course.id)
                model = self._entity_to_model(course, model)
            else:
                model = self._entity_to_model(course)
            
            model.save()
            return self._model_to_entity(model)
        except CourseModel.DoesNotExist:
            model = self._entity_to_model(course)
            model.save()
            return self._model_to_entity(model)
    
    def find_by_id(self, course_id: str) -> Optional[CourseEntity]:
        """Busca un curso por ID"""
        try:
            model = CourseModel.objects.get(id=course_id)
            return self._model_to_entity(model)
        except CourseModel.DoesNotExist:
            return None
    
    def find_by_aula(self, aula: str) -> Optional[CourseEntity]:
        """Busca un curso por aula"""
        try:
            model = CourseModel.objects.get(aula=aula)
            return self._model_to_entity(model)
        except CourseModel.DoesNotExist:
            return None
    
    def find_all(self) -> List[CourseEntity]:
        """Retorna todos los cursos"""
        models = CourseModel.objects.all()
        return [self._model_to_entity(model) for model in models]
    
    def find_active(self) -> List[CourseEntity]:
        """Retorna todos los cursos activos"""
        # 'is_active' removed from domain; return all courses
        return self.find_all()
    
    def delete(self, course_id: str) -> bool:
        """Elimina un curso"""
        try:
            CourseModel.objects.get(id=course_id).delete()
            return True
        except CourseModel.DoesNotExist:
            return False


class DjangoSessionRepository(SessionRepository):
    """Implementación del repositorio de sesiones usando Django ORM"""
    
    def _model_to_entity(self, model: SessionModel) -> SessionEntity:
        """Convierte un modelo Django a entidad del dominio"""
        return SessionEntity(
            id=str(model.id),
            course_id=str(model.course.id),
            name=model.name,
            start_time=model.start_time,
            end_time=model.end_time,
            created_at=model.created_at,
            updated_at=model.updated_at
        )
    
    def _entity_to_model(self, entity: SessionEntity, model: Optional[SessionModel] = None) -> SessionModel:
        """Convierte una entidad del dominio a modelo Django"""
        if model is None:
            model = SessionModel()
        
        if entity.id:
            model.id = entity.id
        model.course_id = entity.course_id
        model.name = entity.name
        model.start_time = entity.start_time
        model.end_time = entity.end_time
        # entity no longer holds is_active; do not set model.is_active here
        
        return model
    
    def save(self, session: SessionEntity) -> SessionEntity:
        """Guarda una sesión"""
        try:
            if session.id:
                model = SessionModel.objects.get(id=session.id)
                model = self._entity_to_model(session, model)
            else:
                model = self._entity_to_model(session)
            
            model.save()
            return self._model_to_entity(model)
        except SessionModel.DoesNotExist:
            model = self._entity_to_model(session)
            model.save()
            return self._model_to_entity(model)
    
    def find_by_id(self, session_id: str) -> Optional[SessionEntity]:
        """Busca una sesión por ID"""
        try:
            model = SessionModel.objects.get(id=session_id)
            return self._model_to_entity(model)
        except SessionModel.DoesNotExist:
            return None
    
    def find_by_course_id(self, course_id: str) -> List[SessionEntity]:
        """Busca sesiones por curso"""
        models = SessionModel.objects.filter(course_id=course_id)
        return [self._model_to_entity(model) for model in models]
    
    def find_active_session(self) -> Optional[SessionEntity]:
        """Busca la sesión activa actual"""
        # Try to find an explicitly active session if the field exists; otherwise
        # infer active session from start/end times (current time within interval).
        try:
            # Infer active session by checking start_time/end_time window
            now = datetime.now()
            models = SessionModel.objects.filter(start_time__isnull=False, end_time__isnull=False)
            for m in models:
                if m.start_time and m.end_time and m.start_time <= now <= m.end_time:
                    return self._model_to_entity(m)
            return None
        except Exception:
            return None
    
    def find_all(self) -> List[SessionEntity]:
        """Retorna todas las sesiones"""
        models = SessionModel.objects.all()
        return [self._model_to_entity(model) for model in models]
    
    def delete(self, session_id: str) -> bool:
        """Elimina una sesión"""
        try:
            SessionModel.objects.get(id=session_id).delete()
            return True
        except SessionModel.DoesNotExist:
            return False
