from fastapi import APIRouter
from app.services.llm import llm
from langchain_core.messages import HumanMessage, SystemMessage
from app.schemas.chat import RequestFormat, ResponseFormat
from app.services.rag import SYSTEM_PROMPT

router = APIRouter()

@router.post("/chat/")
async def chat_endpoint(request: RequestFormat):
    user_message = request.request 

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=user_message),
        ]

    ai_msg = llm.invoke(messages)

    return {"response": ai_msg.content if hasattr(ai_msg, "content") else str(ai_msg)}