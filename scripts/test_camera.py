import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE','asistencia_inteligente.settings')
import django
django.setup()

from monitoring.realtime.video_stream import get_stream
import time
from pathlib import Path

out_dir = Path(__file__).resolve().parents[1] / 'tmp'
out_dir.mkdir(exist_ok=True)
outfile = out_dir / 'camera_test.jpg'

stream = get_stream()
try:
    stream.start()
    print('Stream started, waiting for frames...')
    time.sleep(1.0)
    frame_bytes = stream.get_frame()
    if not frame_bytes:
        print('No frame captured')
    else:
        with open(outfile, 'wb') as f:
            f.write(frame_bytes)
        print('WROTE', str(outfile))
finally:
    try:
        stream.stop()
    except Exception:
        pass
