from fastapi import APIRouter, UploadFile, File, Request
from fastapi.responses import JSONResponse

from app.models.schemas import GestureResponse, NoHandResponse
from app.services.gesture_logic import classify_gesture, get_action
from app.utils.image_utils import decode_image, resize_frame
from app.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter()


@router.post(
    "/detect-gesture",
    response_model=GestureResponse,
    summary="Detect gesture from an uploaded image",
    responses={
        200: {"model": GestureResponse, "description": "Gesture detected successfully"},
        200: {"model": NoHandResponse, "description": "No hand found in image"},
        400: {"description": "Invalid or unreadable image"},
    },
)
async def detect_gesture(
    request: Request,
    file: UploadFile = File(..., description="JPEG or PNG image containing a hand"),
) -> JSONResponse:
    """
    Upload an image and receive the detected hand gesture with its mapped action.
    Returns `gesture: none` when no hand is detected.
    """
    data = await file.read()
    logger.info("Received image upload: %s (%d bytes)", file.filename, len(data))

    frame = decode_image(data)
    frame = resize_frame(frame, width=640)

    # Access the shared tracker attached to app state
    tracker = request.app.state.tracker
    landmarks = tracker.detect(frame)

    if landmarks is None:
        logger.info("No hand detected in uploaded image")
        return JSONResponse(
            content=NoHandResponse().model_dump(),
            status_code=200,
        )

    gesture = classify_gesture(landmarks)
    action = get_action(gesture)
    logger.info("Gesture: %s → action: %s", gesture, action)

    return JSONResponse(
        content=GestureResponse(gesture=gesture, confidence=1.0, action=action).model_dump(),
        status_code=200,
    )
