# mcp2

A small MCP (Model Context Protocol) currency server, plus a host script that
connects an LLM to it via the OpenAI Responses API.

## What's here

- **`server.py`** — an MCP server (stdio transport) exposing:
  - **Tools**: `convert_currency`, `get_exchange_rate`
  - **Resource**: `rates://current` — the exchange-rate table
  - **Prompt**: `currency_report` — generates a "convert 100 X into every other currency" request
- **`host.py`** — launches `server.py` as a subprocess, pulls its resource and prompt,
  exposes its tools to an OpenAI-compatible LLM, and runs the tool-calling loop end to end.

## Setup

1. [Install uv](https://docs.astral.sh/uv/getting-started/installation/) if you don't have it.
2. Install dependencies:
   ```powershell
   uv sync
   ```
3. Copy `.env.example` to `.env` and fill in your real values. Any OpenAI-compatible
   endpoint works here — OpenAI itself, or a self-hosted model via Ollama, vLLM,
   LM Studio, etc.:
   ```
   OPENAI_BASE_URL=<your OpenAI-compatible endpoint>
   OPENAI_API_KEY=<your API key>
   OPENAI_MODEL=<model id your endpoint expects>
   ```

## Running

Run the host script (this starts `server.py` itself as a subprocess — no need to run it separately):
```powershell
uv run python host.py
```

Expected output, in order:
1. The `rates://current` resource contents.
2. The generated `currency_report` prompt text.
3. One `Model called: ...` line per tool call the model makes.
4. The model's final answer.
