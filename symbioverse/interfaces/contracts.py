from pydantic import BaseModel


class WorldHook(BaseModel):
    name: str
    summary: str
    emotion_tag: str


class RealityNotification(BaseModel):
    title: str
    body: str
    priority: str = "normal"
