"""Construye el objeto Model de pydantic-ai a partir del string de config.toml.

Formatos soportados (en `model =` dentro de config.toml):

  anthropic:claude-sonnet-4-5        -> necesita ANTHROPIC_API_KEY en .env
  google-gla:gemini-2.0-flash        -> necesita GEMINI_API_KEY en .env (gratis)
  groq:llama-3.3-70b-versatile       -> necesita GROQ_API_KEY en .env (gratis)
  ollama:qwen2.5-coder:7b            -> 100% local y gratis, requiere Ollama corriendo

Para los tres primeros, pydantic-ai resuelve todo solo con el string (lee la
env var correcta). Ollama es un caso especial: no es un proveedor nativo de
pydantic-ai, así que lo armamos como un modelo "compatible con OpenAI"
apuntando al servidor local de Ollama.
"""

from __future__ import annotations

from pydantic_ai.models import Model

OLLAMA_PREFIX = "ollama:"
OLLAMA_BASE_URL = "http://localhost:11434/v1"


def build_model(model_string: str) -> Model | str:
    """Devuelve lo que pydantic_ai.Agent espera como `model`.

    Para proveedores nativos (anthropic, google-gla, groq, openai...) alcanza
    con devolver el string tal cual: pydantic-ai lo resuelve solo.
    Para Ollama armamos el objeto Model a mano.
    """
    if model_string.startswith(OLLAMA_PREFIX):
        return _build_ollama_model(model_string.removeprefix(OLLAMA_PREFIX))

    return model_string


def _build_ollama_model(ollama_model_name: str) -> Model:
    from pydantic_ai.models.openai import OpenAIChatModel
    from pydantic_ai.providers.openai import OpenAIProvider

    provider = OpenAIProvider(base_url=OLLAMA_BASE_URL, api_key="ollama")
    return OpenAIChatModel(ollama_model_name, provider=provider)
