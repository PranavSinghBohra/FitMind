from fastapi import APIRouter
from pydantic import BaseModel
from services import plan_generator, research_fetcher, chat_service

router = APIRouter()

class UserProfile(BaseModel):
    session_id: str
    age: int
    sex: str
    weight: float
    height: float
    goal: str
    activity_level: str

class ChatMessage(BaseModel):
    session_id: str
    message: str

@router.post("/generate")
async def generate_plan(profile: UserProfile):
    plan = await plan_generator.generate(profile)
    return plan

@router.get("/research")
async def get_research(goal: str):
    papers = await research_fetcher.fetch(goal)
    return papers

@router.post("/chat")
async def chat(message: ChatMessage):
    response = await chat_service.chat(message.session_id, message.message)
    return response