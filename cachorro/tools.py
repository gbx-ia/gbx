"""Herramientas (tools) que el agente puede usar.

Son funciones Python comunes y corrientes. pydantic-ai arma el schema que
el modelo ve a partir de las type hints + el docstring, así que escribí
docstrings claros: son parte de la "interfaz" para la IA, no solo para humanos.

YAGNI a propósito: arrancamos con lo mínimo útil para programar. Si después
necesitás más (editar con diff, git integrado, etc.) se agregan como
funciones nuevas acá y se suman a la lista `ALL_TOOLS` al final.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

MAX_FILE_BYTES = 200_000
SHELL_TIMEOUT_SECONDS = 60


def read_file(file_path: str) -> str:
    """Lee y devuelve el contenido completo de un archivo de texto."""
    path = Path(file_path)
    if not path.exists():
        return f"ERROR: el archivo '{file_path}' no existe."
    if not path.is_file():
        return f"ERROR: '{file_path}' no es un archivo."

    data = path.read_bytes()
    if len(data) > MAX_FILE_BYTES:
        return (
            f"ERROR: el archivo pesa {len(data)} bytes, supera el límite de "
            f"{MAX_FILE_BYTES}. Pedí un archivo más chico o dividilo."
        )
    return data.decode("utf-8", errors="replace")


def write_file(file_path: str, content: str) -> str:
    """Crea o sobreescribe un archivo con el contenido dado. Crea carpetas padre si faltan."""
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return f"OK: escribí {len(content)} caracteres en '{file_path}'."


def list_directory(directory_path: str = ".") -> str:
    """Lista archivos y carpetas dentro de un directorio (no recursivo)."""
    path = Path(directory_path)
    if not path.exists():
        return f"ERROR: el directorio '{directory_path}' no existe."

    entries = sorted(path.iterdir(), key=lambda p: (p.is_file(), p.name.lower()))
    lines = [f"{'' if e.is_file() else ''} {e.name}" for e in entries]
    return "\n".join(lines) if lines else "(directorio vacío)"


def search_text(pattern: str, directory_path: str = ".") -> str:
    """Busca un texto literal dentro de todos los archivos de un directorio (recursivo).

    Devuelve hasta 50 coincidencias con formato 'archivo:línea: texto'.
    """
    matches: list[str] = []
    root = Path(directory_path)
    if not root.exists():
        return f"ERROR: el directorio '{directory_path}' no existe."

    skip_dirs = {".git", ".venv", "node_modules", "__pycache__"}
    for file_path in root.rglob("*"):
        if not file_path.is_file():
            continue
        if any(part in skip_dirs for part in file_path.parts):
            continue
        try:
            text = file_path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for line_number, line in enumerate(text.splitlines(), start=1):
            if pattern in line:
                matches.append(f"{file_path}:{line_number}: {line.strip()}")
                if len(matches) >= 50:
                    return "\n".join(matches) + "\n... (truncado en 50 resultados)"

    return "\n".join(matches) if matches else "Sin coincidencias."


def run_shell_command(command: str) -> str:
    """Ejecuta un comando de shell y devuelve stdout+stderr. Usar con criterio."""
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=SHELL_TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired:
        return f"ERROR: el comando superó el timeout de {SHELL_TIMEOUT_SECONDS}s."

    output = result.stdout.strip()
    error_output = result.stderr.strip()
    parts = []
    if output:
        parts.append(f"stdout:\n{output}")
    if error_output:
        parts.append(f"stderr:\n{error_output}")
    parts.append(f"exit_code: {result.returncode}")
    return "\n".join(parts)


ALL_TOOLS = [read_file, write_file, list_directory, search_text, run_shell_command]
