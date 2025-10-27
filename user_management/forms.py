from django import forms
from .domain.entities import Student, Course


class StudentForm(forms.Form):
    first_name = forms.CharField(max_length=100, label='Nombres', widget=forms.TextInput(attrs={'class': 'control'}))
    last_name = forms.CharField(max_length=100, label='Apellidos', widget=forms.TextInput(attrs={'class': 'control'}))
    email = forms.EmailField(label='Email', widget=forms.EmailInput(attrs={'class': 'control'}))
    course = forms.ChoiceField(label='Curso', choices=[], widget=forms.Select(attrs={'class': 'control', 'required': 'required'}), required=True)
    aula = forms.CharField(max_length=50, label='Aula', required=False, widget=forms.TextInput(attrs={'class': 'control'}))
    photo = forms.FileField(label='Foto Estudiante', required=False, widget=forms.ClearableFileInput(attrs={'class': 'control'}))
    embedding = forms.CharField(label='Embedding facial generado', required=False, widget=forms.TextInput(attrs={'class': 'control'}))

    def __init__(self, *args, **kwargs):
        courses = kwargs.pop('courses', [])
        super().__init__(*args, **kwargs)
        # courses: list of Course entities
        # If there are courses, present a placeholder plus the course choices so the user must select one
        if courses:
            choices = [('', '-- Selecciona un curso --')] + [(getattr(c, 'id', ''), getattr(c, 'name', '')) for c in courses]
        else:
            # No courses: show informative placeholder (still required, so form cannot be submitted)
            choices = [('', 'No hay cursos disponibles')]
        self.fields['course'].choices = choices


class CourseForm(forms.Form):
    name = forms.CharField(max_length=200, label='Nombre del curso', widget=forms.TextInput(attrs={'class': 'control', 'required': 'required'}))
    description = forms.CharField(label='Descripción', required=False, widget=forms.Textarea(attrs={'class': 'control','rows':3}))
    aula = forms.CharField(max_length=20, label='Aula / Código', widget=forms.TextInput(attrs={'class': 'control', 'required': 'required'}))
    session = forms.IntegerField(label='Sesión', min_value=1, required=False, widget=forms.NumberInput(attrs={'class': 'control'}))
    schedule = forms.ChoiceField(label='Horario', choices=[('','-- Selecciona horario --'),('08:00 - 10:00','08:00 - 10:00'),('10:00 - 12:00','10:00 - 12:00'),('14:00 - 16:00','14:00 - 16:00')], required=True, widget=forms.Select(attrs={'class': 'control'}))
    instructor = forms.CharField(max_length=200, label='Profesor', widget=forms.TextInput(attrs={'class': 'control', 'required': 'required'}))

    def clean_aula(self):
        """Validate that the aula is unique (except when editing and keeping same aula)."""
        aula = self.cleaned_data.get('aula')
        if not aula:
            return aula
        try:
            from .models import Course as CourseModel
            initial_aula = None
            try:
                initial_aula = self.initial.get('aula')
            except Exception:
                initial_aula = None

            if initial_aula and initial_aula == aula:
                return aula

            if CourseModel.objects.filter(aula=aula).exists():
                raise forms.ValidationError('Ya existe un curso con esa aula.')
        except forms.ValidationError:
            raise
        except Exception:
            try:
                print('Warning: could not validate unique aula for CourseForm')
            except Exception:
                pass
        return aula
