from src.config import get_settings
from src.costs import get_tracker


def get_chat_model(temperature: float = 0.0):
    from langchain_groq import ChatGroq

    settings = get_settings()
    return ChatGroq(
        model=settings.groq_model,
        temperature=temperature,
        api_key=settings.groq_api_key,
        callbacks=[get_tracker()],
    )
