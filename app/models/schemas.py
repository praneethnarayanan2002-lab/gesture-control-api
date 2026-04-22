from pydantic import BaseModel, Field


class GestureResponse(BaseModel):
    gesture: str = Field(..., examples=["peace"], description="Detected gesture label")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Detection confidence (rule-based: 1.0 or 0.0)")
    action: str = Field(..., examples=["volume_up"], description="Mapped action for the gesture")


class NoHandResponse(BaseModel):
    gesture: str = Field(default="none", description="No hand detected")
    confidence: float = Field(default=0.0)
    action: str = Field(default="no_action")


class WebSocketFrame(BaseModel):
    gesture: str
    action: str


class ErrorResponse(BaseModel):
    error: str
