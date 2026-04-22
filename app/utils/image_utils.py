import cv2
import numpy as np
from fastapi import HTTPException


def decode_image(data: bytes) -> np.ndarray:
    """Decode raw image bytes into an OpenCV BGR frame."""
    arr = np.frombuffer(data, dtype=np.uint8)
    frame = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if frame is None:
        raise HTTPException(status_code=400, detail="Invalid image: could not decode bytes.")
    return frame


def resize_frame(frame: np.ndarray, width: int = 640) -> np.ndarray:
    """Resize frame to target width while preserving aspect ratio."""
    h, w = frame.shape[:2]
    if w == 0:
        return frame
    scale = width / w
    new_h = int(h * scale)
    return cv2.resize(frame, (width, new_h), interpolation=cv2.INTER_AREA)
