"""
anti_spoof.py - Deteccion de vida (anti-spoofing) para captura facial.

Usa dos modelos MiniFASNet del proyecto Face-AntiSpoofing
(https://github.com/hairymax/Face-AntiSpoofing), entrenados sobre
CelebA-Spoof y ejecutados con OpenCV DNN:

  - AntiSpoofing_bin_1.5_128.onnx: clasificador binario real/falso
  - AntiSpoofing_print-replay_1.5_128.onnx: especializado en detectar
    fotos impresas y pantallas (replay)

El score final es el MINIMO de ambos modelos: los dos deben coincidir
en que el rostro es real. Como el resultado por frame es ruidoso, el
llamador debe promediar varios frames (ver capture_face.py) en lugar
de decidir con un unico frame.
"""

import os
import sys

import cv2
import numpy as np

MODELS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "models")
MODEL_PATHS = [
    os.path.join(MODELS_DIR, "AntiSpoofing_bin_1.5_128.onnx"),
    os.path.join(MODELS_DIR, "AntiSpoofing_print-replay_1.5_128.onnx"),
]

# El modelo fue entrenado con recortes del rostro expandidos 1.5x
BBOX_EXPANSION = 1.5
INPUT_SIZE = 128

# Probabilidad minima (promediada en el tiempo) de la clase "real"
# para aceptar la captura. Subir si siguen pasando fotos; bajar si
# bloquea rostros reales con mala iluminacion.
LIVENESS_THRESHOLD = 0.7

_nets = None


def is_available():
    """Indica si al menos un modelo anti-spoofing esta disponible."""
    return any(os.path.exists(p) for p in MODEL_PATHS)


def _get_nets():
    """Carga los modelos disponibles una sola vez (lazy)."""
    global _nets
    if _nets is None:
        _nets = []
        for path in MODEL_PATHS:
            if not os.path.exists(path):
                print(f"ADVERTENCIA: Modelo anti-spoofing no encontrado: "
                      f"{os.path.basename(path)}", file=sys.stderr)
                continue
            try:
                _nets.append(cv2.dnn.readNetFromONNX(path))
            except cv2.error as e:
                print(f"ADVERTENCIA: No se pudo cargar {os.path.basename(path)}: {e}",
                      file=sys.stderr)
    return _nets


def _crop_expanded_face(image, bbox, expansion=BBOX_EXPANSION):
    """
    Recorta un cuadrado centrado en el rostro, expandido `expansion` veces
    el lado mayor del bbox. Las zonas fuera de la imagen se rellenan con negro,
    igual que en el pipeline de entrenamiento del modelo.
    """
    real_h, real_w = image.shape[:2]
    x, y, w, h = bbox
    side = int(max(w, h) * expansion)
    xc, yc = x + w / 2, y + h / 2
    x0, y0 = int(xc - side / 2), int(yc - side / 2)

    x1, y1 = max(x0, 0), max(y0, 0)
    x2, y2 = min(x0 + side, real_w), min(y0 + side, real_h)

    crop = image[y1:y2, x1:x2]
    crop = cv2.copyMakeBorder(
        crop,
        top=y1 - y0, bottom=(y0 + side) - y2,
        left=x1 - x0, right=(x0 + side) - x2,
        borderType=cv2.BORDER_CONSTANT, value=(0, 0, 0),
    )
    return crop


def liveness_score(image, face_data):
    """
    Calcula la probabilidad de que el rostro detectado sea una persona real.

    Args:
        image: Frame BGR de OpenCV
        face_data: Fila de deteccion de YuNet (x, y, w, h, ...)

    Returns:
        float or None: minimo entre los modelos de la probabilidad de la
        clase "real" (indice 0), o None si ningun modelo esta disponible.
    """
    nets = _get_nets()
    if not nets:
        return None

    bbox = (float(face_data[0]), float(face_data[1]),
            float(face_data[2]), float(face_data[3]))
    crop = _crop_expanded_face(image, bbox)
    crop = cv2.resize(crop, (INPUT_SIZE, INPUT_SIZE))

    # BGR, [0,1], CHW, con dimension de batch (igual que en entrenamiento)
    blob = crop.transpose(2, 0, 1).astype(np.float32)[None] / 255.0

    worst = 1.0
    for net in nets:
        net.setInput(blob)
        logits = net.forward().flatten()
        exp = np.exp(logits - logits.max())
        probs = exp / exp.sum()
        worst = min(worst, float(probs[0]))  # indice 0 = rostro real

    return worst


def check_liveness(image, face_data):
    """
    Evalua un unico frame contra el umbral. Para decisiones estables
    conviene promediar liveness_score() de varios frames.

    Returns:
        tuple: (is_real: bool or None, score: float)
    """
    score = liveness_score(image, face_data)
    if score is None:
        return None, 0.0
    return score >= LIVENESS_THRESHOLD, score
