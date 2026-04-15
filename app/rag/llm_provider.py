from langchain_openai import ChatOpenAI

from app.core.config import settings


def build_chat_model() -> ChatOpenAI:
    provider = settings.llm_provider.strip().lower()

    if provider == "zhipu":
        if not settings.zhipu_api_key:
            raise ValueError("ZHIPU_API_KEY is empty. Set it in .env before calling QA API.")

        return ChatOpenAI(
            model=settings.model_name,
            api_key=settings.zhipu_api_key,
            base_url=settings.zhipu_base_url,
            temperature=settings.llm_temperature,
        )

    if provider == "openai_compatible":
        if not settings.openai_api_key:
            raise ValueError("OPENAI_API_KEY is empty. Set it in .env before calling QA API.")
        if not settings.openai_base_url:
            raise ValueError("OPENAI_BASE_URL is empty. Set it in .env before calling QA API.")

        return ChatOpenAI(
            model=settings.model_name,
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url,
            temperature=settings.llm_temperature,
        )

    raise ValueError("LLM_PROVIDER must be 'zhipu' or 'openai_compatible'.")
