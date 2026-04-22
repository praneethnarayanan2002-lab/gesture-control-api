# Gesture Control API

Production-ready hand gesture recognition API built with **FastAPI**, **MediaPipe**, and **OpenCV**.

## Features

| Feature | Details |
|---------|---------|
| REST endpoint | `POST /api/v1/detect-gesture` — upload an image, get a gesture label |
| WebSocket stream | `WS /ws/gesture` — live webcam feed processed in real-time |
| Gestures | `fist`, `open_palm`, `peace`, `3_fingers`, `unknown` |
| Gesture → Action | `pause`, `play`, `volume_up`, `next_track` |
| Swagger UI | Available at `/docs` |

## Project Structure

```
gesture_control_project/
├── app/
│   ├── main.py              # FastAPI app entry point
│   ├── routes/
│   │   ├── gesture.py       # POST /api/v1/detect-gesture
│   │   └── websocket.py     # WS /ws/gesture
│   ├── services/
│   │   ├── hand_tracker.py  # MediaPipe Hands wrapper
│   │   └── gesture_logic.py # Rule-based classifier + action map
│   ├── models/
│   │   └── schemas.py       # Pydantic response models
│   └── utils/
│       ├── image_utils.py   # Decode / resize helpers
│       └── logger.py        # Centralised logging
├── requirements.txt
├── Dockerfile
└── README.md
```

## Quick Start

### 1. Create and activate a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate   # macOS / Linux
# Windows: venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the server

```bash
uvicorn app.main:app --reload
```

The API is now available at `http://127.0.0.1:8000`.  
Interactive docs: `http://127.0.0.1:8000/docs`

## API Reference

### `POST /api/v1/detect-gesture`

Upload a JPEG or PNG image containing a hand.

**Request** — `multipart/form-data`
- `file`: image file

**Response**
```json
{
  "gesture": "peace",
  "confidence": 1.0,
  "action": "volume_up"
}
```

When no hand is detected:
```json
{
  "gesture": "none",
  "confidence": 0.0,
  "action": "no_action"
}
```

**curl example**
```bash
curl -X POST http://127.0.0.1:8000/api/v1/detect-gesture \
     -F "file=@/path/to/hand.jpg"
```

### `WS /ws/gesture`

Connect with any WebSocket client (browser, `websocat`, Postman).

**Stream payload**
```json
{ "gesture": "fist", "action": "pause" }
```

**websocat example**
```bash
websocat ws://127.0.0.1:8000/ws/gesture
```

> The WebSocket endpoint captures from the machine's default webcam (`/dev/video0` on Linux, `0` on macOS/Windows). It does **not** work inside Docker.

## Gesture → Action Map

| Gesture | Fingers | Action |
|---------|---------|--------|
| `fist` | 0 | `pause` |
| `open_palm` | 5 | `play` |
| `peace` | index + middle | `volume_up` |
| `3_fingers` | index + middle + ring | `next_track` |
| `unknown` | other | `no_action` |

## Docker (REST only)

```bash
docker build -t gesture-api .
docker run -p 8000:8000 gesture-api
```

> The WebSocket webcam stream requires host device access and is not available in the default Docker setup.
