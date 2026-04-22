import urllib.request
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision
from typing import Optional

from app.utils.logger import get_logger

logger = get_logger(__name__)

_MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/"
    "hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
)
# Stored at project root so it survives hot-reloads
_MODEL_PATH = Path(__file__).resolve().parents[2] / "hand_landmarker.task"


def _ensure_model() -> str:
    """Download the MediaPipe hand landmark model on first run."""
    if not _MODEL_PATH.exists():
        logger.info("Downloading hand landmark model to %s ...", _MODEL_PATH)
        urllib.request.urlretrieve(_MODEL_URL, _MODEL_PATH)
        logger.info("Model download complete")
    return str(_MODEL_PATH)


class HandTracker:
    """Wraps the MediaPipe Tasks HandLandmarker for single-hand detection."""

    def __init__(
        self,
        min_detection_confidence: float = 0.7,
        min_presence_confidence: float = 0.5,
        min_tracking_confidence: float = 0.5,
    ) -> None:
        model_path = _ensure_model()
        base_options = mp_python.BaseOptions(model_asset_path=model_path)
        options = mp_vision.HandLandmarkerOptions(
            base_options=base_options,
            num_hands=1,
            min_hand_detection_confidence=min_detection_confidence,
            min_hand_presence_confidence=min_presence_confidence,
            min_tracking_confidence=min_tracking_confidence,
            running_mode=mp_vision.RunningMode.IMAGE,
        )
        self._detector = mp_vision.HandLandmarker.create_from_options(options)
        logger.info("HandTracker initialised using Tasks API")

    def detect(self, frame: np.ndarray) -> Optional[list]:
        """
        Run hand landmark detection on a BGR frame.
        Returns the 21-landmark list for the first hand found, or None.
        Landmarks have .x, .y, .z attributes (same interface as before).
        """
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        result = self._detector.detect(mp_image)

        if not result.hand_landmarks:
            return None

        landmarks = result.hand_landmarks[0]  # list of NormalizedLandmark
        logger.debug("Hand detected with %d landmarks", len(landmarks))
        return landmarks

    def close(self) -> None:
        self._detector.close()
        logger.info("HandTracker closed")
