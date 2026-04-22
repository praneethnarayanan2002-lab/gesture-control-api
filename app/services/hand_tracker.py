import cv2
import mediapipe as mp
import numpy as np
from typing import Optional

from app.utils.logger import get_logger

logger = get_logger(__name__)


class HandTracker:
    """Wraps MediaPipe Hands for single-hand landmark detection."""

    def __init__(
        self,
        static_image_mode: bool = False,
        min_detection_confidence: float = 0.7,
        min_tracking_confidence: float = 0.5,
    ) -> None:
        self._mp_hands = mp.solutions.hands
        self._hands = self._mp_hands.Hands(
            static_image_mode=static_image_mode,
            max_num_hands=1,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence,
        )
        logger.info("HandTracker initialised (max_num_hands=1)")

    def detect(self, frame: np.ndarray) -> Optional[list]:
        """
        Run hand landmark detection on a BGR frame.
        Returns the 21-landmark list for the first hand found, or None.
        """
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self._hands.process(rgb)

        if not results.multi_hand_landmarks:
            return None

        landmarks = results.multi_hand_landmarks[0].landmark
        logger.debug("Hand detected with %d landmarks", len(landmarks))
        return list(landmarks)

    def close(self) -> None:
        self._hands.close()
        logger.info("HandTracker closed")
