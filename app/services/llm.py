from langchain_openai import AzureChatOpenAI
from app.config import settings

llm = AzureChatOpenAI(
    azure_deployment=settings.azure_openai_deployment,
    api_version=settings.azure_openai_api_version,
    azure_endpoint=settings.azure_openai_endpoint,
    openai_api_key=settings.azure_openai_api_key,
    temperature=0
)