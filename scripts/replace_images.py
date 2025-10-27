import os
from PIL import Image, ImageDraw, ImageFont


def make_image(path, color, text, size=(600,600)):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img = Image.new('RGB', size, color)
    draw = ImageDraw.Draw(img)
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
    img.save(path, format='PNG')


def main():
    base = os.path.join('media', 'module_options')
    make_image(os.path.join(base, 'manejo_usuario.png'), (52,152,219), 'Manejo Usuario')
    make_image(os.path.join(base, 'analitica.png'), (46,204,113), 'Analítica')
    make_image(os.path.join(base, 'monitoreo.png'), (231,76,60), 'Monitoreo')

    # replace logo in static
    static_logo = os.path.join('static', 'img', 'logo-placeholder.png')
    make_image(static_logo, (40,116,166), 'Iniciar')

    print('Images created')


if __name__ == '__main__':
    main()
