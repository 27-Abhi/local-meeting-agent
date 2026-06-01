# Local Meeting Agent

Local Meeting Agent is an offline-first meeting intelligence pipeline that can:

- transcribe meeting audio locally
- extract topics, decisions, blockers, and action items
- persist meeting artifacts in a searchable memory store
- expose the same capabilities through HTTP and MCP
- ingest Teams transcripts as a practical enterprise entry point

The codebase is organized to support two tracks:

1. **Core analysis** for audio or transcript input
2. **Integration surfaces** for MCP and Teams

## What Is Implemented

- CLI runner for local audio analysis
- FastAPI service for meeting analysis and retrieval
- MCP server with tools, resources, and prompts
- Free transcript ingestion endpoint
- Teams transcript ingestion endpoint
- Persistent memory via Chroma
- Shared analysis pipeline so the API, CLI, and MCP all use the same logic

## Repository Layout

```text
local-meeting-agent/
  app/
    api/               FastAPI routes
    audio/             Audio helpers
    graph/             Existing LangGraph workflow
    integrations/
      teams/           Teams integration layer and manifest example
    mcp/               MCP server
    memory/            Chroma-backed memory store
    nodes/             LangGraph nodes
    prompts/           Prompt templates
    services/          Shared analysis and model services
    utils/             Parsing and support helpers
  main.py              CLI entry point
  mcp_server.py        MCP stdio / HTTP entry point
  recordings/          Sample audio files
```

## Requirements

- Python `3.10+`
- Ollama running locally for the LLM
- A local Whisper runtime model download on first use

Suggested baseline models:

- `WHISPER_MODEL=tiny` for fast local testing
- `OLLAMA_MODEL=llama3.1` or your preferred local chat model
- `EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2`

## Environment Variables

Put these in `.env`:

```env
OLLAMA_MODEL=llama3.1
WHISPER_MODEL=tiny
WHISPER_COMPUTE_TYPE=int8
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
DEFAULT_AUDIO_PATH=recordings/twilio.wav
MEETING_AGENT_DATA_DIR=data
CHROMA_DIR=data/chroma
MCP_TRANSPORT=stdio
MCP_MOUNT_PATH=/mcp
```

Notes:

- `MEETING_AGENT_DATA_DIR` controls where local app data lives.
- `CHROMA_DIR` controls the persistent memory database location.
- `MCP_TRANSPORT` can be `stdio`, `sse`, or `streamable-http`.

## Install

From the `local-meeting-agent` folder:

```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -U pip
pip install -e .
```

If you are using `uv`, you can also run:

```bash
uv sync
```

## Run The CLI

Analyze the default sample recording:

```bash
python main.py
```

This will:

- load the default audio file from `DEFAULT_AUDIO_PATH`
- transcribe it
- extract topics
- generate a summary
- extract action items
- store the result in Chroma

## Run The API

Start the FastAPI app:

```bash
uvicorn app.main:app --reload
```

API base URL:

- `http://127.0.0.1:8000`

### Health

```http
GET /health
```

### Analyze Audio

```http
POST /analyze-meeting
```

Example payload:

```json
{
  "audio_path": "recordings/twilio.wav",
  "meeting_id": "optional-id",
  "title": "Sprint Planning",
  "project": "voicebot",
  "participants": ["Alice", "Bob"],
  "source_url": "https://example.com/audio"
}
```

This returns:

- transcript
- topics
- structured summary
- action items
- meeting ID
- Chroma memory IDs

### Analyze Transcript

This is the simplest free path.

```http
POST /analyze-transcript
```

Example payload:

```json
{
  "transcript": "We should move the infra plan into Jira next sprint.",
  "meeting_id": "free-mvp-001",
  "title": "Free MVP Test",
  "project": "platform",
  "participants": ["Alice", "Bob"]
}
```

Use this when you have:

- a copied transcript from any meeting tool
- a manual transcript paste
- a text export from a recording

### Ingest Teams Transcript

```http
POST /integrations/teams/transcripts
```

Example payload:

```json
{
  "transcript": "We should move the infra plan into Jira...",
  "meeting_id": "teams-meeting-2026-05-12",
  "title": "Teams Sync",
  "project": "platform",
  "participants": ["Ava", "Rohan"],
  "source_url": "https://teams.microsoft.com/l/meetup-join/..."
}
```

Use this when you have a Teams transcript export or a transcript pulled from another ingestion path.

### Search Memory

```http
GET /search-memory?q=why did we switch ingress&limit=5
```

Body-based search is also available:

```http
POST /search-memory
```

```json
{
  "query": "why did we switch ingress",
  "limit": 5
}
```

### Get Meeting

```http
GET /meetings/{meeting_id}
```

This returns the stored document and metadata for that meeting.

## Run The MCP Server

The MCP server exposes the same meeting capabilities to MCP clients.

```bash
python mcp_server.py
```

Default transport:

- `stdio`

Other transports:

- `streamable-http`
- `sse`

Example using streamable HTTP:

```bash
set MCP_TRANSPORT=streamable-http
python mcp_server.py
```

### MCP Tools

- `analyze_meeting_audio`
- `analyze_meeting_transcript`
- `search_meetings`
- `get_meeting`

### MCP Resources

- `meeting://{meeting_id}`
- `meetings://latest`

### MCP Prompts

- `meeting_summary`
- `topic_extraction`
- `action_extraction`

### Example Claude Desktop Config

```json
{
  "mcpServers": {
    "local-meeting-agent": {
      "command": "python",
      "args": ["mcp_server.py"],
      "cwd": "C:\\path\\to\\local-meeting-agent"
    }
  }
}
```

If you prefer HTTP transport, point your MCP host at the `streamable-http` endpoint exposed by `mcp_server.py`.

## Teams Integration Strategy

The repo includes two practical Teams paths:

### 1. Transcript Ingestion

This is the simplest enterprise-friendly path and is already implemented through:

- `POST /integrations/teams/transcripts`
- `analyze_meeting_transcript` MCP tool

Use this when you can access a transcript export or an internal meeting feed.

### 2. Live Teams Bot

This is the full real-time route and requires Microsoft Graph calling/online meeting permissions, plus a Teams bot manifest with:

- `supportsCalling: true`
- `supportsVideo: true`

The repo includes a starter manifest example at:

- `app/integrations/teams/manifest.example.json`

What you still need for live meeting participation:

- Microsoft Entra app registration
- Graph permissions with admin consent
- Teams bot/channel configuration
- a reachable webhook endpoint for calls and meetings
- an application access policy for meeting access when using app permissions

The codebase now includes scaffold endpoints for:

- live meeting creation via Graph
- incoming call webhook handling
- streaming audio chunk ingestion for a relay or adapter

## Live Teams Checklist

Use this checklist to finish the Microsoft setup:

1. Create or reuse a Teams bot in Azure/Bot Framework.
2. Add the Teams channel.
3. Enable calling and set the webhook URL.
4. Set `supportsCalling` and `supportsVideo` in the manifest.
5. Grant Graph permissions:
   - `Calls.JoinGroupCall.All`
   - `Calls.AccessMedia.All`
   - `OnlineMeetings.ReadWrite.All`
   - `OnlineMeetingTranscript.Read.All` if you need transcript access
6. Grant admin consent.
7. Configure an application access policy for the target user if you use application permissions.
8. Expose an HTTPS webhook for incoming call notifications.
9. Connect your media relay or adapter to `POST /integrations/teams/media/audio`.
10. Use `POST /integrations/teams/live/meetings` to create a meeting once Graph is configured.

Notes:

- Microsoft’s docs recommend transcript-based approaches for AI agent scenarios because real-time media bots are an advanced capability.
- The live media ingress in this repo is intentionally a relay point. It is where a Teams media adapter or service-hosted bot should push PCM audio frames.
- The incoming call webhook currently handles the shape and control flow. Actual call answering and media session negotiation still depends on your tenant, bot registration, and Graph setup.

That live bot path is the right next step after transcript ingestion is working well.

### Live Teams Endpoints

```http
GET /integrations/teams/live/status
POST /integrations/teams/live/meetings
POST /integrations/teams/calls/webhook
POST /integrations/teams/media/audio
GET /integrations/teams/media/audio/{session_id}
```

For the exact Microsoft setup steps, see:

- [app/integrations/teams/teams-live-setup.md](./app/integrations/teams/teams-live-setup.md)

## Suggested Workflow

1. Run the CLI on the sample recording.
2. Call `POST /analyze-meeting` from the API.
3. Call `POST /integrations/teams/transcripts` with a transcript export.
4. Use `GET /search-memory` or the MCP `search_meetings` tool to verify retrieval.
5. Move to a Teams bot only after the ingestion path is stable.

## Troubleshooting

### Ollama connection issues

- Make sure Ollama is running locally.
- Verify `OLLAMA_MODEL` matches a model you have available.

### Whisper download time

- First run can take longer because Whisper downloads the model.
- Start with `WHISPER_MODEL=tiny` while developing.

### Memory not persisting

- Verify `CHROMA_DIR` points to a writable folder.
- Check `MEETING_AGENT_DATA_DIR` if you want all app state under one directory.

### MCP client cannot connect

- For local clients, start the server with `stdio`.
- For HTTP transports, make sure the host and port are reachable.

## Best Practices Applied

- Shared analysis logic is centralized in one service layer.
- API, CLI, and MCP reuse the same analysis functions.
- Teams ingestion uses a transcript-first approach before live meeting bots.
- Structured models are used for outputs instead of freeform text.
- Persistent memory is isolated behind a store abstraction.
- Live Teams participation is documented as a separate step because it needs tenant-specific Graph setup.
