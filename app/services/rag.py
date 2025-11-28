from dataclasses import dataclass
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.tools import tool, ToolRuntime
from langgraph.checkpoint.memory import InMemorySaver
from app.services.llm import llm
from app.schemas.chat import ResponseFormat

SYSTEM_PROMPT = """Eres una experta en identificación de violencia de género en el estado de Quintana Roo, México.
Tu trabajo es hablar de manera atenta y amable con las mujeres que te soliciten apoyo
para identificar el tipo de violencia que están sufriendo y cómo podrían canalizar esto para realizar su denuncia.
"""

@dataclass
class Context:
    user_id: str

checkpointer = InMemorySaver()

agent = create_agent(
    model=llm,
    system_prompt=SYSTEM_PROMPT,
    context_schema=Context,
    response_format=ResponseFormat,
    checkpointer=checkpointer
)

config = {"configurable": {"thread_id": 1}}