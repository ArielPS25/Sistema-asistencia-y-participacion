# Arquitectura Hexagonal - Sistema de Asistencia Inteligente

## Descripción General

Este proyecto implementa un **Sistema de Asistencia Inteligente** utilizando **Arquitectura Hexagonal** (también conocida como Ports and Adapters) con **Django**. El sistema automatiza el registro de asistencia y monitoreo de participación estudiantil mediante reconocimiento facial y visión por computadora.

## Estructura de la Arquitectura Hexagonal

### Principios Aplicados

1. **Separación de Responsabilidades**: Cada capa tiene una responsabilidad específica
2. **Inversión de Dependencias**: Las capas internas no dependen de las externas
3. **Testabilidad**: La lógica de negocio es independiente de frameworks
4. **Flexibilidad**: Fácil intercambio de adaptadores externos

### Capas de la Arquitectura

```
┌─────────────────────────────────────────────────────────────┐
│                    INFRASTRUCTURE LAYER                     │
│  ┌─────────────────┐  ┌─────────────────┐  ┌──────────────┐ │
│  │   Django ORM    │  │  Django Admin   │  │   REST API   │ │
│  │   (Models)      │  │   (Admin.py)    │  │   (Views)    │ │
│  └─────────────────┘  └─────────────────┘  └──────────────┘ │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                    APPLICATION LAYER                        │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │                  Use Cases                              │ │
│  │  • StudentUseCases    • AttendanceUseCases             │ │
│  │  • CourseUseCases     • ParticipationUseCases          │ │
│  │  • SessionUseCases    • ReportUseCases                 │ │
│  └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                      DOMAIN LAYER                           │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐   │
│  │   Entities   │  │ Repositories │  │  Value Objects   │   │
│  │   (Core      │  │ (Interfaces) │  │   (Enums)        │   │
│  │   Business   │  │              │  │                  │   │
│  │   Logic)     │  │              │  │                  │   │
│  └──────────────┘  └──────────────┘  └──────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## Aplicaciones del Sistema

### 1. **user_management** - Gestión de Usuarios y Base de Datos

**Responsabilidades:**
- Gestión de estudiantes, cursos y sesiones
- Configuración del sistema
- Administración de usuarios
- Copias de seguridad

**Estructura:**
```
user_management/
├── domain/
│   ├── entities.py          # Student, Course, Session
│   └── repositories.py      # Interfaces de repositorios
├── application/
│   └── use_cases.py         # Casos de uso de negocio
├── infrastructure/
│   └── repositories.py      # Implementaciones Django ORM
├── models.py                # Modelos Django
└── admin.py                 # Configuración Django Admin
```

**Entidades Principales:**
- `Student`: Información personal y académica del estudiante
- `Course`: Datos del curso (nombre, código, instructor)
- `Session`: Sesiones de clase con control de tiempo

### 2. **monitoring** - Monitoreo en Tiempo Real

**Responsabilidades:**
- Reconocimiento facial en tiempo real
- Registro automático de asistencia
- Detección de gestos de participación
- Eventos de detección

**Estructura:**
```
monitoring/
├── domain/
│   ├── entities.py          # FacialRecognition, Attendance, Participation
│   └── repositories.py      # Interfaces de repositorios
├── application/
│   └── use_cases.py         # Lógica de monitoreo
├── infrastructure/
│   └── repositories.py      # Implementaciones Django ORM
├── models.py                # Modelos Django
└── admin.py                 # Configuración Django Admin
```

**Entidades Principales:**
- `FacialRecognition`: Eventos de reconocimiento facial
- `Attendance`: Registro de asistencia con entrada/salida
- `Participation`: Participaciones detectadas (mano levantada, verbal)
- `DetectionEvent`: Eventos de detección en tiempo real
- `SessionMonitoring`: Monitoreo de estadísticas de sesión

### 3. **analytics** - Reportes y Estadísticas

**Responsabilidades:**
- Cálculo de puntos y porcentajes de participación
- Generación de reportes PDF/Excel
- Gráficos y estadísticas
- Métricas de rendimiento

**Estructura:**
```
analytics/
├── domain/
│   ├── entities.py          # ParticipationScore, SessionReport, Analytics
│   └── repositories.py      # Interfaces de repositorios
├── application/
│   └── use_cases.py         # Lógica de análisis y reportes
├── infrastructure/
│   └── repositories.py      # Implementaciones Django ORM
├── models.py                # Modelos Django
└── admin.py                 # Configuración Django Admin
```

**Entidades Principales:**
- `ParticipationScore`: Puntuaciones de participación por estudiante
- `AttendanceStatistics`: Estadísticas de asistencia por sesión
- `SessionReport`: Reportes generados (PDF, Excel, CSV)
- `StudentAnalytics`: Análisis histórico de estudiantes
- `CourseAnalytics`: Análisis a nivel de curso

## Implementación de Patrones

### 1. Repository Pattern

**Interfaces (Domain Layer):**
```python
class StudentRepository(ABC):
    @abstractmethod
    def save(self, student: Student) -> Student:
        pass
    
    @abstractmethod
    def find_by_id(self, student_id: str) -> Optional[Student]:
        pass
```

**Implementaciones (Infrastructure Layer):**
```python
class DjangoStudentRepository(StudentRepository):
    def save(self, student: Student) -> Student:
        # Implementación usando Django ORM
        pass
```

### 2. Use Case Pattern

**Application Layer:**
```python
class StudentUseCases:
    def __init__(self, student_repository: StudentRepository):
        self.student_repository = student_repository
    
    def create_student(self, student_id: str, first_name: str, ...):
        # Lógica de negocio pura
        student = Student(...)
        return self.student_repository.save(student)
```

### 3. Entity Pattern

**Domain Layer:**
```python
@dataclass
class Student:
    id: Optional[str] = None
    student_id: str = ""
    first_name: str = ""
    
    def deactivate(self) -> None:
        # Lógica de negocio en la entidad
        self.is_active = False
        self.updated_at = datetime.now()
```

## Configuración Django Admin

### Características Implementadas

1. **Interfaces Personalizadas**: Fieldsets organizados por funcionalidad
2. **Acciones Masivas**: Operaciones en lote (iniciar sesiones, marcar asistencia)
3. **Filtros y Búsqueda**: Navegación eficiente de datos
4. **Campos de Solo Lectura**: Protección de datos críticos
5. **Validaciones**: Reglas de negocio aplicadas en el admin

### Ejemplo de Configuración

```python
@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('student_id', 'full_name', 'email', 'course', 'is_active')
    list_filter = ('is_active', 'course', 'created_at')
    search_fields = ('student_id', 'first_name', 'last_name', 'email')
    
    fieldsets = (
        ('Información Personal', {
            'fields': ('student_id', 'first_name', 'last_name', 'email')
        }),
        ('Información Académica', {
            'fields': ('course', 'is_active')
        }),
    )
```

## Beneficios de la Arquitectura

### 1. **Mantenibilidad**
- Código organizado por responsabilidades
- Fácil localización y modificación de funcionalidades
- Separación clara entre lógica de negocio y framework

### 2. **Testabilidad**
- Lógica de negocio independiente de Django
- Fácil creación de tests unitarios
- Mocking de dependencias externas

### 3. **Escalabilidad**
- Fácil adición de nuevas funcionalidades
- Intercambio de adaptadores (base de datos, APIs)
- Separación de concerns permite desarrollo paralelo

### 4. **Flexibilidad**
- Independencia del framework web
- Posibilidad de múltiples interfaces (web, API, CLI)
- Adaptación a diferentes bases de datos

## Flujo de Datos

### Ejemplo: Crear un Estudiante

1. **Request** → Django Admin Form
2. **Infrastructure** → `StudentAdmin.save_model()`
3. **Application** → `StudentUseCases.create_student()`
4. **Domain** → `Student` entity validation
5. **Infrastructure** → `DjangoStudentRepository.save()`
6. **Database** → Django ORM persistence

### Ejemplo: Reconocimiento Facial

1. **External System** → Camera/OpenCV detection
2. **Infrastructure** → API endpoint receives data
3. **Application** → `FacialRecognitionUseCases.process_detection()`
4. **Domain** → `FacialRecognition` entity creation
5. **Application** → `AttendanceUseCases.mark_entry()` if confident
6. **Infrastructure** → Multiple repository saves

## Tecnologías Integradas

### Core Framework
- **Django 5.0**: Framework web principal
- **SQLite**: Base de datos por defecto
- **Django Admin**: Interface de administración

### Arquitectura
- **Dataclasses**: Entidades del dominio
- **ABC (Abstract Base Classes)**: Interfaces de repositorios
- **Type Hints**: Tipado estático para mejor mantenibilidad

### Futuras Integraciones
- **OpenCV**: Reconocimiento facial y detección de gestos
- **MediaPipe**: Detección de landmarks faciales
- **ReportLab**: Generación de reportes PDF
- **Pandas**: Procesamiento de datos
- **Matplotlib**: Generación de gráficos

## Comandos de Desarrollo

### Configuración Inicial
```bash
# Crear migraciones
python manage.py makemigrations

# Aplicar migraciones
python manage.py migrate

# Crear superusuario
python manage.py createsuperuser

# Ejecutar servidor de desarrollo
python manage.py runserver
```

### Acceso al Sistema
- **Admin Interface**: http://localhost:8000/admin/
- **API Endpoints**: http://localhost:8000/api/ (futuro)

## Conclusión

Esta implementación de Arquitectura Hexagonal con Django proporciona una base sólida y escalable para el Sistema de Asistencia Inteligente. La separación clara de responsabilidades, junto con la flexibilidad de Django Admin, permite un desarrollo ágil y mantenible del sistema de monitoreo educativo.

La arquitectura está preparada para integrar las tecnologías de visión por computadora y machine learning necesarias para el reconocimiento facial y detección de participación, manteniendo la lógica de negocio independiente de estas implementaciones técnicas específicas.
