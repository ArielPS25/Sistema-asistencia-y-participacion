import cv2
import numpy as np
import threading
import time
from django.conf import settings
import base64
import pickle
from io import BytesIO

# Optional high-quality face embedding extractor
try:
    import face_recognition
    _HAS_FACE_RECOG = True
except Exception:
    face_recognition = None
    _HAS_FACE_RECOG = False

class VideoStream:
    def __init__(self, camera_index=0):
        """Inicializa el stream de video.
        
        Args:
            camera_index (int): Índice de la cámara (0 para la webcam por defecto)
        """
        self.camera_index = camera_index
        self.cap = None
        self.is_running = False
        self.frame = None
        self.lock = threading.Lock()
    # Recognition related
        self.known_encodings = None  # list of (student_id, np.array)
        
    def start(self):
        """Inicia la captura de video en un thread separado."""
        if not self.is_running:
            self.cap = cv2.VideoCapture(self.camera_index)
            if not self.cap.isOpened():
                raise ValueError(f"No se pudo abrir la cámara {self.camera_index}")
            
            self.is_running = True
            self.thread = threading.Thread(target=self._capture_loop)
            self.thread.daemon = True
            self.thread.start()
    
    def stop(self):
        """Detiene la captura de video."""
        self.is_running = False
        if self.thread is not None:
            self.thread.join()
        if self.cap is not None:
            self.cap.release()
    
    def _capture_loop(self):
        """Loop principal de captura de frames."""
        while self.is_running:
            ret, frame = self.cap.read()
            if ret:
                with self.lock:
                    self.frame = frame
            time.sleep(1/30)  # limitar a ~30fps

    # ----- Face / embedding helpers -----
    def _image_bytes_to_array(self, img_bytes: bytes):
        """Convierte bytes de imagen (jpeg/png) a array BGR para OpenCV."""
        arr = np.frombuffer(img_bytes, np.uint8)
        img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
        return img

    def _serialize_encoding(self, encoding: np.ndarray) -> bytes:
        return pickle.dumps(encoding)

    def _deserialize_encoding(self, data: bytes) -> np.ndarray:
        return pickle.loads(data)

    def compute_face_encodings_from_frame(self, frame):
        """Devuelve lista de 128-d encodings para cada cara en el frame.
        Requiere face_recognition disponible; si no, retorna [].
        """
        if not _HAS_FACE_RECOG:
            return []
        # face_recognition expects RGB
        rgb = frame[:, :, ::-1]
        try:
            encs = face_recognition.face_encodings(rgb)
            return encs
        except Exception:
            return []

    def load_known_encodings(self, student_cases):
        """Carga encodings desde el repositorio de estudiantes.
        student_cases: instancia de StudentUseCases (o repositorio compatible)
        """
        enc_list = []
        students = student_cases.get_all_students()
        for s in students:
            data = getattr(s, 'facial_encoding', None)
            if not data:
                continue
            # data puede ser bytes pickled de un encoding, o bytes de imagen subida
            try:
                enc = self._deserialize_encoding(data)
                enc_list.append((str(s.id), enc))
            except Exception:
                # intentar procesar como imagen
                try:
                    img = self._image_bytes_to_array(data)
                    encs = self.compute_face_encodings_from_frame(img)
                    if encs:
                        enc = encs[0]
                        enc_list.append((str(s.id), enc))
                        # serializar y actualizar via repository is left to caller
                except Exception:
                    continue
        self.known_encodings = enc_list
        return enc_list

    def recognize_face(self, frame, tolerance=0.6):
        """Reconoce la cara en el frame y retorna (student_id, distance) o (None, None).
        Usa encodings cargadas en self.known_encodings.
        """
        if not _HAS_FACE_RECOG:
            return None, None
        if self.known_encodings is None:
            return None, None
        encs = self.compute_face_encodings_from_frame(frame)
        if not encs:
            return None, None
        query = encs[0]
        best_id = None
        best_dist = None
        for sid, known in self.known_encodings:
            try:
                dist = np.linalg.norm(known - query)
            except Exception:
                continue
            if best_dist is None or dist < best_dist:
                best_dist = float(dist)
                best_id = sid
        if best_dist is not None and best_dist <= tolerance:
            return best_id, best_dist
        return None, best_dist
    
    def get_frame(self):
        """Obtiene el último frame capturado como JPEG.
        
        Returns:
            bytes: Frame codificado en JPEG o None si no hay frame
        """
        if self.frame is None:
            return None
            
        with self.lock:
            # Convertir frame a JPEG
            _, buffer = cv2.imencode('.jpg', self.frame)
            return buffer.tobytes()
    
    def get_frame_base64(self):
        """Obtiene el último frame como string base64.
        
        Returns:
            str: Frame codificado en base64 para uso en src de imagen
        """
        jpeg_bytes = self.get_frame()
        if jpeg_bytes is None:
            return None
        return 'data:image/jpeg;base64,' + base64.b64encode(jpeg_bytes).decode()

# Instancia global para compartir entre requests
stream = None

def get_stream():
    """Singleton para obtener/crear la instancia del stream."""
    global stream
    if stream is None:
        stream = VideoStream()
    return stream