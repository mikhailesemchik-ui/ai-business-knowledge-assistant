"""LLM client wrapper for LangChain ChatOpenAI."""

from functools import lru_cache

from langchain_openai import ChatOpenAI
from pydantic import SecretStr


class LLMClient:
    """Client for LLM operations using LangChain."""

    def __init__(self, api_key: str, model: str = "gpt-4-turbo-preview"):
        """
        Initialize LLM client.

        Args:
            api_key: OpenAI API key
            model: Model name (default: gpt-4-turbo-preview)
        """
        self._api_key = api_key
        self.llm = ChatOpenAI(
            api_key=SecretStr(api_key),
            model=model,
            temperature=0.0,  # Deterministic for factual answers
        )

    def generate(self, prompt: str, temperature: float = 0.0) -> str:
        """
        Generate response from LLM.

        Args:
            prompt: Input prompt
            temperature: Sampling temperature (0.0 = deterministic)

        Returns:
            Generated text response
        """
        # Create a new instance with specified temperature if different
        if temperature != 0.0:
            llm = ChatOpenAI(
                api_key=SecretStr(self._api_key),
                model=self.llm.model_name,
                temperature=temperature,
            )
        else:
            llm = self.llm

        response = llm.invoke(prompt)
        content = response.content
        if isinstance(content, list):
            return str(content[0]) if content else ""
        return str(content) if content else ""

    async def agenerate(self, prompt: str, temperature: float = 0.0) -> str:
        """
        Async version of generate.

        Args:
            prompt: Input prompt
            temperature: Sampling temperature (0.0 = deterministic)

        Returns:
            Generated text response
        """
        # Create a new instance with specified temperature if different
        if temperature != 0.0:
            llm = ChatOpenAI(
                api_key=SecretStr(self._api_key),
                model=self.llm.model_name,
                temperature=temperature,
            )
        else:
            llm = self.llm

        response = await llm.ainvoke(prompt)
        content = response.content
        if isinstance(content, list):
            return str(content[0]) if content else ""
        return str(content) if content else ""


@lru_cache()
def get_llm_client(api_key: str, model: str) -> LLMClient:
    """
    Get cached LLM client instance.

    Args:
        api_key: OpenAI API key
        model: Model name

    Returns:
        LLMClient instance (singleton)
    """
    return LLMClient(api_key, model)
