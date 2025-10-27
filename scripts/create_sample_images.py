import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'asistencia_inteligente.settings')
django.setup()

from monitoring.models import ModuleOption
from PIL import Image, ImageDraw, ImageFont
from django.core.files import File


def make_image(path, color, text):
    size = (600, 600)
    img = Image.new('RGB', size, color)
    draw = ImageDraw.Draw(img)
    # Try to use a default font; Pillow will choose one
    try:
        font = ImageFont.truetype('arial.ttf', 40)
    except Exception:
        font = ImageFont.load_default()

    try:
        bbox = draw.textbbox((0, 0), text, font=font)
        w = bbox[2] - bbox[0]
        h = bbox[3] - bbox[1]
    except Exception:
        try:
            w, h = font.getsize(text)
        except Exception:
            w, h = (100, 30)
    draw.text(((size[0]-w)/2, (size[1]-h)/2), text, fill='white', font=font)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path, format='PNG')


def main():
    samples = [
        ('user_management', (52, 152, 219), 'Usuarios'),
        ('analytics', (46, 204, 113), 'Reportes'),
        ('monitoring', (231, 76, 60), 'Monitoreo'),
    ]

    for key, color, label in samples:
        filename = f'{key}.png'
        filepath = os.path.join('media', 'module_options', filename)
        make_image(filepath, color, label)

        try:
            opt = ModuleOption.objects.get(key=key)
        except ModuleOption.DoesNotExist:
            print(f'No existe ModuleOption con key={key}, omitiendo')
            continue

        # Asignar la imagen al campo ImageField
        with open(filepath, 'rb') as f:
            django_file = File(f)
            opt.image.save(filename, django_file, save=True)
            print(f'Asignada imagen {filename} a {key}')


if __name__ == '__main__':
    main()
