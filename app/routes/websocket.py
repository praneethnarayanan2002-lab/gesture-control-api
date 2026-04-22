import asyncio

import cv2
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.services.gesture_logic import classify_gesture, get_action
from app.utils.image_utils import resize_frame
from app.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter()

SKIP_FRAMES = 2       # process every Nth frame to improve throughput
FRAME_DELAY = 0.033   # ~30 FPS cap between processed frames


@router.websocket("/ws/gesture")
async def websocket_gesture(websocket: WebSocket) -> None:
    """
    Stream real-time gesture predictions from the device webcam.
    Sends JSON: {"gesture": "...", "action": "..."} on each processed frame.
    """
    await websocket.accept()
    logger.info("WebSocket client connected")

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        logger.error("Cannot open webcam (device 0)")
        await websocket.send_json({"error": "webcam unavailable"})
        await websocket.close()
        return

    tracker = websocket.app.state.tracker
    frame_count = 0

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                logger.warning("Webcam read failed — closing WebSocket")
                await websocket.send_json({"error": "camera read failed"})
                break

            frame_count += 1
            # Skip frames to reduce CPU load; still yield control to the event loop
            if frame_count % SKIP_FRAMES != 0:
                await asyncio.sleep(0)
                continue

            frame = resize_frame(frame, width=320)
            landmarks = tracker.detect(frame)

            gesture = classify_gesture(landmarks) if landmarks else "none"
            action = get_action(gesture)

            await websocket.send_json({"gesture": gesture, "action": action})
            await asyncio.sleep(FRAME_DELAY)

    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected")
    except Exception as exc:
        logger.exception("Unexpected WebSocket error: %s", exc)
    finally:
        cap.release()
        logger.info("Webcam released")
