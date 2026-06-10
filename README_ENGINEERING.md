# LLM Task Dialogue Agent - Engineering Version

This copy is prepared as a resume-friendly engineering version of the course project.

## What Changed

- Environment-based configuration with `.env.example`.
- No hardcoded third-party API key in MCP tool servers.
- Reusable MCP stdio client to avoid starting a tool server for every call.
- Docker Compose layout for Redis, reject, intent, NLU, and entry services.
- Health check endpoints for service orchestration.
- Structured trace logging helpers for request-level observability.

## Local Run

```bash
cp .env.example .env
# Fill API_KEY and AMAP_MAPS_API_KEY in .env
bash server.sh
```

## Docker Run

```bash
cp .env.example .env
# Fill API_KEY and AMAP_MAPS_API_KEY in .env
docker compose up --build
```

Entry service:

```text
http://localhost:8080
```

Health checks:

```text
GET http://localhost:8080/health
GET http://localhost:8007/health
GET http://localhost:8008/health
GET http://localhost:8009/health
```

## Tests

```bash
python -m unittest discover -s tests
python -m compileall -q start.py client config function_call mcp_core train utils
```

## Service Topology

```text
Socket.IO client
  -> entry/start.py
  -> rewrite + arbitration + reject + correlation + chat
  -> NLU/function_call/chatnlu_infer.py
  -> intent recall/train/intent_infer.py
  -> LLM Function Calling
  -> DM layer
  -> MCP tools/weather, maps, music
  -> NLG
```
