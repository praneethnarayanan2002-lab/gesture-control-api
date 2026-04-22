import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.routes.gesture import router as gesture_router
from app.routes.websocket import router as ws_router
from app.services.hand_tracker import HandTracker
from app.utils.logger import get_logger

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: initialise the shared HandTracker (static_image_mode=True for REST uploads)
    logger.info("Starting up Gesture Control API...")
    app.state.tracker = HandTracker(static_image_mode=True)
    yield
    # Shutdown: release MediaPipe resources
    logger.info("Shutting down Gesture Control API...")
    app.state.tracker.close()


app = FastAPI(
    title="Gesture Control API",
    description=(
        "Production-ready API for real-time hand gesture recognition "
        "using MediaPipe and OpenCV. Exposes a REST endpoint for image uploads "
        "and a WebSocket endpoint for live webcam streaming."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# Allow all origins in development; tighten for production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    duration_ms = (time.perf_counter() - start) * 1000
    logger.info(
        "%s %s → %d (%.1f ms)",
        request.method,
        request.url.path,
        response.status_code,
        duration_ms,
    )
    return response


app.include_router(gesture_router, prefix="/api/v1", tags=["Gesture Detection"])
app.include_router(ws_router, tags=["WebSocket Streaming"])


@app.get("/", tags=["Health"], summary="Health check")
async def root() -> JSONResponse:
    return JSONResponse({"status": "ok", "docs": "/docs", "version": "1.0.0"})
