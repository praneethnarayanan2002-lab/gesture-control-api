from typing import Optional

from app.utils.logger import get_logger

logger = get_logger(__name__)

# Landmark indices (MediaPipe Hands convention)
WRIST = 0
THUMB_CMC, THUMB_MCP, THUMB_IP, THUMB_TIP = 1, 2, 3, 4
INDEX_MCP, INDEX_PIP, INDEX_DIP, INDEX_TIP = 5, 6, 7, 8
MIDDLE_MCP, MIDDLE_PIP, MIDDLE_DIP, MIDDLE_TIP = 9, 10, 11, 12
RING_MCP, RING_PIP, RING_DIP, RING_TIP = 13, 14, 15, 16
PINKY_MCP, PINKY_PIP, PINKY_DIP, PINKY_TIP = 17, 18, 19, 20

# Maps gesture labels to application actions
GESTURE_ACTION_MAP: dict[str, str] = {
    "fist": "pause",
    "open_palm": "play",
    "peace": "volume_up",
    "3_fingers": "next_track",
    "unknown": "no_action",
    "none": "no_action",
}


def _is_finger_extended(landmarks: list, tip_idx: int, pip_idx: int) -> bool:
    """Return True when a finger tip is above its PIP joint (lower y = higher on screen)."""
    return landmarks[tip_idx].y < landmarks[pip_idx].y


def _is_thumb_extended(landmarks: list) -> bool:
    """
    Thumb extension check using x-axis comparison relative to wrist side.
    Works for both left and right hands captured by a front-facing camera.
    """
    wrist_x = landmarks[WRIST].x
    mcp_x = landmarks[THUMB_MCP].x
    tip_x = landmarks[THUMB_TIP].x

    # Thumb is on the right side of the wrist → extended when tip is further right
    if mcp_x > wrist_x:
        return tip_x > landmarks[THUMB_IP].x
    # Thumb is on the left side of the wrist → extended when tip is further left
    return tip_x < landmarks[THUMB_IP].x


def _count_extended_fingers(landmarks: list) -> tuple[int, list[bool]]:
    """Return (count, [thumb, index, middle, ring, pinky]) extended flags."""
    fingers = [
        _is_thumb_extended(landmarks),
        _is_finger_extended(landmarks, INDEX_TIP, INDEX_PIP),
        _is_finger_extended(landmarks, MIDDLE_TIP, MIDDLE_PIP),
        _is_finger_extended(landmarks, RING_TIP, RING_PIP),
        _is_finger_extended(landmarks, PINKY_TIP, PINKY_PIP),
    ]
    return sum(fingers), fingers


def classify_gesture(landmarks: list) -> str:
    """
    Map 21 MediaPipe hand landmarks to a gesture label.

    Rules:
      fist      → 0 fingers extended
      open_palm → 5 fingers extended
      peace     → index + middle extended, others closed
      3_fingers → index + middle + ring extended, others closed
      unknown   → anything else
    """
    count, flags = _count_extended_fingers(landmarks)
    thumb, index, middle, ring, pinky = flags

    if count == 0:
        gesture = "fist"
    elif count == 5:
        gesture = "open_palm"
    elif index and middle and not thumb and not ring and not pinky:
        gesture = "peace"
    elif index and middle and ring and not thumb and not pinky:
        gesture = "3_fingers"
    else:
        gesture = "unknown"

    logger.debug("Fingers extended: %d → gesture: %s", count, gesture)
    return gesture


def get_action(gesture: str) -> str:
    """Look up the application action for a gesture label."""
    return GESTURE_ACTION_MAP.get(gesture, "no_action")
