# LLM Task Dialogue Agent

An engineering-oriented in-vehicle dialogue agent that combines classical NLU, LLM function calling, rejection detection, multi-turn context handling, and MCP-based tool execution. The system takes a text query from an upstream ASR layer and routes it to vehicle skills, weather, maps, music, chat, or rejection.

This repository is prepared as a deployable and resume-friendly version of the original project. It removes hardcoded API keys, centralizes environment configuration, adds health checks, and provides Docker Compose orchestration for the main services.

## What This Project Does

- Handles short, noisy, and context-dependent in-vehicle voice queries.
- Uses BERT-style models for intent recall and rejection detection.
- Uses an LLM to perform function calling over a filtered tool schema.
- Normalizes extracted slots into executable tool parameters.
- Calls MCP tools for weather, maps, and music actions.
- Maintains short-term dialogue context with Redis.
- Streams chat fallback responses back to the client through Socket.IO.

## Architecture

```text
ASR text query
  -> Socket.IO entry service (start.py)
  -> query rewrite
  -> parallel arbitration / reject / correlation / NLU / chat
  -> task branch:
       BERT intent recall -> filtered function schema -> LLM function calling
       -> slot normalization -> DM layer -> MCP tool execution -> NLG
  -> non-task branch:
       reject gate -> correlation repair -> chat fallback or rejection
  -> Socket.IO response frames
```

## Service Topology

```text
Client
  -> start.py                    # Flask + Socket.IO entry service, port 8080
  -> train/reject_infer.py        # rejection classifier, port 8007
  -> train/intent_infer.py        # intent recall classifier, port 8008
  -> function_call/chatnlu_infer.py # LLM function-calling NLU, port 8009
  -> Redis                        # short-term dialogue memory
  -> mcp_core/*                   # MCP tools for weather, maps, and music
```

## Repository Layout

```text
client/          HTTP clients for rewrite, arbitration, reject, NLU, chat, and NLG
config/          intent maps, slot schema, and environment helpers
function_call/   LLM function-calling NLU, tool schema, slot processing, DM layer
mcp_core/        MCP client and tool servers for maps, weather, and music
train/           intent/reject training, inference services, model definitions, data
utils/           Redis helper, logging, and tracing helpers
tests/           lightweight engineering unit tests
start.py         Socket.IO entry service and orchestration layer
dialog.py        interactive Socket.IO client
docker-compose.yml
```

## Models

The project uses two trained classifiers:

- Intent recall model: `train/models/bert.py`
  - Backbone: `chinese_roberta_wwm_ext`
  - Task: multi-class intent recall over 439 intent/function classes
  - Output: top-5 candidate intent IDs

- Rejection model: `train/models/bert_tiny.py`
  - Backbone: `roberta_tiny_clue`
  - Task: binary rejection classification
  - Labels: `0 = reject`, `1 = accept`

Large model artifacts are intentionally excluded from Git:

```text
train/pretrained/
train/saved/
*.ckpt
*.bin
```

To run the full local inference stack, place the required pretrained models and checkpoints in the expected paths, or retrain the classifiers with the commands below.

## Data Format

Training files use a simple tab-separated format:

```text
query<TAB>label
```

Examples:

```text
turn on the air conditioner    14
meaningless noisy query        0
```

Intent data lives under:

```text
train/data/intent/train.txt
train/data/intent/dev.txt
train/data/intent/test.txt
train/data/intent/class.txt
```

Reject data lives under:

```text
train/data/reject/train.txt
train/data/reject/dev.txt
train/data/reject/test.txt
train/data/reject/class.txt
```

## Environment Setup

Create a local environment file:

```bash
cp .env.example .env
```

Fill in the required API keys:

```bash
API_KEY="Bearer your-volcengine-api-key"
AMAP_MAPS_API_KEY=your-amap-api-key
```

Important variables:

- `BASE_URL`: LLM chat-completion endpoint for rewrite, arbitration, correlation, NLG, and function calling.
- `BOT_URL`: Bot/chat endpoint for open-domain fallback.
- `AMAP_MAPS_API_KEY`: AMap API key used by map/weather MCP tools.
- `REDIS_HOST` / `REDIS_PORT` / `REDIS_DB`: Redis connection settings.
- `REJECT_URL` / `INTENT_URL` / `NLU_URL`: Internal service URLs.
- `SERVICE_HTTP_TIMEOUT` / `LLM_HTTP_TIMEOUT`: Request timeout controls.

## Local Run

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Start the service stack:

```bash
bash server.sh
```

The entry service listens on:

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

## Docker Run

```bash
cp .env.example .env
docker compose up --build
```

Docker Compose starts Redis, reject, intent, NLU, and entry services.

## Socket.IO Client

Run the interactive client:

```bash
python dialog.py
```

The client emits a `request_nlu` event with:

```json
{
  "query": "navigate to the nearest charging station",
  "sender_id": "demo-user",
  "trace_id": "demo-trace",
  "enable_dm": true
}
```

The server responds on the same `request_nlu` event. Chat fallback responses may be streamed as multiple frames:

```text
status = 0   start frame
status = 1   middle frame
status = 2   end frame
status = -1  rejection
```

## Training

Train the intent model:

```bash
cd train
python run.py --model bert --data intent
```

Train the reject model:

```bash
cd train
python run.py --model bert_tiny --data reject
```

Training saves checkpoints under `train/saved/<dataset>/`.

## Evaluation

The repository contains model-level and system-level evaluation scripts:

```bash
python e2e_score.py
python -m unittest discover -s tests
```

Benchmark clients are available under `test/` for intent, reject, and NLU service testing.

## Engineering Notes

- `start.py` submits NLU, arbitration, rejection, correlation, and chat requests in parallel to reduce perceived latency.
- Arbitration remains the decision gate; parallel calls are speculative and only consumed if the selected branch needs them.
- Redis stores short-term context by `sender_id`, including recent service state and rewrite/chat history.
- `utils/tracing.py` provides lightweight trace IDs and span logs for debugging multi-service requests.
- `config/settings.py` centralizes environment variable loading and required-setting validation.
- This repository does not implement ASR. It expects upstream ASR to provide the text query.

## Limitations and Production TODOs

- Add a safer structured parser for function-call arguments where needed.
- Add dedicated offline evaluation sets for arbitration, correlation, and rejection threshold tuning.
- Close unused speculative streaming responses to reduce connection waste.
- Replace Redis string payloads with JSON objects to avoid delimiter parsing issues.
- Add model artifact download instructions or a release pipeline for checkpoints.

## License

This repository is intended for project demonstration and interview discussion. Add a license file before using it as a public production project.
