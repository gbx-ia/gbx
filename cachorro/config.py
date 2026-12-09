"""Configuración de Code Cachorro.

Separa a propósito:
- Secretos (API keys)  -> variables de entorno / archivo .env (NUNCA se commitea)
- Config no-secreta    -> config.toml (modelo elegido, nombre del agente, etc.)

Así podés subir config.toml a git sin miedo, pero el .env se queda local
en cada máquina.
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = PROJECT_ROOT / "config.toml"


@dataclass
class CachorroConfig:
    model: str
    agent_name: str
    max_history_messages: int


def load_config() -> CachorroConfig:
    """Carga .env (secretos) y config.toml (preferencias) en un solo objeto."""
    load_dotenv(PROJECT_ROOT / ".env")

    if not CONFIG_PATH.exists():
        raise FileNotFoundError(
            f"No encontré {CONFIG_PATH}. Copiá config.toml.example a config.toml "
            "y ajustá el modelo que querés usar."
        )

    with CONFIG_PATH.open("rb") as f:
        data = tomllib.load(f)

    agent_section = data.get("agent", {})
    return CachorroConfig(
        model=agent_section.get("model", "anthropic:claude-sonnet-4-5"),
        agent_name=agent_section.get("name", "Cachorro"),
        max_history_messages=agent_section.get("max_history_messages", 40),
    )
