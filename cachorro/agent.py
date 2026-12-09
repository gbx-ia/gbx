"""Arma el Agent de pydantic-ai y expone una funcion simple para correr turnos
de conversacion, manteniendo historial (como hace Code Puppy, pero version
casera).
"""

from __future__ import annotations

from pydantic_ai import Agent
from pydantic_ai.messages import ModelMessage

from cachorro.config import CachorroConfig
from cachorro.model_factory import build_model
from cachorro.system_prompt import SYSTEM_PROMPT
from cachorro.tools import ALL_TOOLS


def build_agent(config: CachorroConfig) -> Agent:
    model = build_model(config.model)
    return Agent(
        model=model,
        system_prompt=SYSTEM_PROMPT,
        tools=ALL_TOOLS,
        name=config.agent_name,
    )


class Conversation:
    """Envoltorio chiquito que guarda el historial y lo recorta si crece de mas.

    Recortar por cantidad de mensajes es una aproximacion simple (no cuenta
    tokens reales). Suficiente para un agente personal; si en algun momento
    se vuelve un problema, se puede sumar compactacion real como hace
    Code Puppy.
    """

    def __init__(self, agent: Agent, max_history_messages: int) -> None:
        self._agent = agent
        self._max_history_messages = max_history_messages
        self._history: list[ModelMessage] = []

    def ask(self, prompt: str) -> str:
        result = self._agent.run_sync(prompt, message_history=self._history)
        self._history = result.all_messages()[-self._max_history_messages :]
        return result.output

    def reset(self) -> None:
        self._history = []
