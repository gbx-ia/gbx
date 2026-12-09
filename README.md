# Code Cachorro

Agente de codigo personal, inspirado en la arquitectura de Code Puppy, pero
100% independiente: sin depender de la red de Walmart, sin su infraestructura,
sin su codigo fuente. Un proyecto tuyo, para usar donde quieras.

## Que es

- Un REPL de terminal que conversa con un modelo de IA y puede leer/escribir
  archivos, listar directorios, buscar texto y correr comandos de shell.
- El modelo es intercambiable con una sola linea en `config.toml`: Anthropic
  Claude, Google Gemini (gratis), Groq (gratis) u Ollama (gratis y local).

## Instalacion en una maquina nueva

Requisitos: [uv](https://docs.astral.sh/uv/) instalado y Python 3.11+
(uv lo descarga solo si hace falta).

```bash
git clone <la-url-de-tu-repo-privado>
cd code-cachorro
uv sync
copy .env.example .env      # en Mac/Linux: cp .env.example .env
```

Editá `.env` y completa la API key del proveedor que vayas a usar (ver
`config.toml` para elegir el proveedor). Despues:

```bash
uv run cachorro
```

## Elegir el modelo

Editá `config.toml`, linea `model = "..."`:

| Proveedor | Valor en config.toml                  | Costo                          |
|-----------|----------------------------------------|---------------------------------|
| Anthropic | `anthropic:claude-sonnet-4-5`          | Pago (creditos de prueba al inicio) |
| Gemini    | `google-gla:gemini-2.0-flash`          | Gratis (tier generoso)          |
| Groq      | `groq:llama-3.3-70b-versatile`         | Gratis (tier generoso)          |
| Ollama    | `ollama:qwen2.5-coder:7b`              | Gratis y local (necesita [Ollama](https://ollama.com) instalado y corriendo) |

## Usar en varias maquinas (sin depender de ninguna red corporativa)

La forma mas simple y gratis: **un repo privado en GitHub**.

1. Cre a un repo privado en tu cuenta personal de GitHub (gratis).
2. `git init` en esta carpeta, `git add .`, `git commit`, `git remote add
   origin <url>`, `git push`.
3. En cada maquina nueva: `git clone <url>`, despues `uv sync`.
4. **El `.env` nunca se sube a git** (esta en `.gitignore` a proposito). En
   cada maquina nueva lo volves a crear a mano copiando `.env.example`, o
   guardas la API key en un gestor de contraseñas (1Password, Bitwarden) y la
   pegas cuando haga falta.
5. Si cambias algo en una maquina: `git add -A && git commit -m "..." && git
   push`. En la otra maquina: `git pull`.

Con esto el **codigo** viaja por git (gratis, versionado, con historial), y
el **secreto** (API key) nunca sale de cada maquina individualmente. Nada
depende de ninguna VPN ni red corporativa: funciona desde cualquier lado con
internet.

### Alternativa sin GitHub

Si no queres usar GitHub, serviria igual cualquier otro remoto git (GitLab,
Codeberg, un pendrive, incluso una carpeta sincronizada por Syncthing/Nextcloud
para el codigo). Lo unico que no deberia sincronizarse nunca por una nube
generica (Dropbox/OneDrive) es la carpeta `.venv` (es pesada y especifica de
cada sistema operativo) ni el archivo `.env` (es secreto).

## Estructura del proyecto

```
code-cachorro/
├── cachorro/
│   ├── cli.py            # REPL de terminal (rich)
│   ├── agent.py           # Arma el Agent de pydantic-ai + maneja historial
│   ├── config.py          # Carga config.toml (no-secreto) y .env (secreto)
│   ├── model_factory.py   # Traduce el string de config.toml a un Model real
│   ├── system_prompt.py   # Personalidad del agente
│   └── tools.py            # Herramientas: leer/escribir archivo, listar, grep, shell
├── config.toml             # Que modelo usar, nombre del agente (se puede commitear)
├── .env.example             # Plantilla de secretos (se copia a .env, que NO se commitea)
└── pyproject.toml           # Dependencias (uv)
```

## Extender el agente

Para sumar una herramienta nueva: agrega una funcion en `cachorro/tools.py`
con un docstring claro (el modelo lo usa como descripcion) y sumala a la
lista `ALL_TOOLS` al final del archivo. Nada mas hace falta tocar.
