from django import forms


class FacialImageForm(forms.Form):
    """Formulario simple para subir una imagen asociada a un reconocimiento facial"""
    student_id = forms.CharField(max_length=20, required=False, label='ID Estudiante')
    session_id = forms.UUIDField(required=False, label='ID Sesión')
    image = forms.ImageField(required=True, label='Imagen')
