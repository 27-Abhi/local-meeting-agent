# Teams Live Setup

This guide covers the Microsoft Teams live-bot path for `local-meeting-agent`.

Important context:

- Microsoft’s guidance treats real-time media bots as an advanced path.
- For AI meeting agents, transcript-based ingestion is usually the preferred production path.
- This repo now includes the live scaffolding, but the Microsoft tenant setup still needs to be done before live join and media negotiation will work.

## What This Guide Covers

1. Microsoft Entra app registration
2. Teams bot registration
3. Microsoft Graph permissions
4. Application access policy for online meetings
5. Teams manifest setup
6. Webhook and media ingress wiring
7. Local testing checklist

## 1. Create The Microsoft Entra App

Create or reuse an app registration in Microsoft Entra ID.

Capture these values:

- tenant ID
- client ID
- client secret or certificate
- bot app ID, if you register a bot separately

Recommended environment variables:

```env
TEAMS_TENANT_ID=your-tenant-id
TEAMS_CLIENT_ID=your-client-id
TEAMS_CLIENT_SECRET=your-client-secret
TEAMS_BOT_APP_ID=your-bot-app-id
TEAMS_BOT_APP_PASSWORD=your-bot-password
TEAMS_ONLINE_MEETING_USER_ID=target-user-object-id
TEAMS_WEBHOOK_URL=https://your-domain.example.com/integrations/teams/calls/webhook
TEAMS_GRAPH_SCOPE=https://graph.microsoft.com/.default
```

## 2. Register The Teams Bot

Use the bot registration flow in Azure / Bot Framework and add the Teams channel.

Microsoft’s current Teams guidance for a calls-and-meetings bot requires:

- `supportsCalling: true`
- `supportsVideo: true`
- Graph permissions configured for the bot’s Microsoft App ID
- admin consent for the required permissions
- a webhook URL for incoming call notifications

In this repo, the example manifest is here:

- `app/integrations/teams/manifest.example.json`

Recommended webhook value:

- `https://<your-host>/integrations/teams/calls/webhook`

## 3. Grant Microsoft Graph Permissions

At minimum, decide whether you are building:

- a transcript-first app
- a live meeting bot
- both

Suggested permissions for the live path:

- `Calls.JoinGroupCall.All`
- `Calls.AccessMedia.All`
- `Calls.InitiateGroupCall.All`
- `OnlineMeetings.ReadWrite.All`
- `OnlineMeetingTranscript.Read.All`

Notes:

- Some permissions require tenant admin consent.
- Some meeting access scenarios also require an application access policy.
- The exact permission set depends on whether you are joining meetings, creating meetings, reading transcripts, or accessing media.

## 4. Configure The Application Access Policy

If your app accesses online meetings with application permissions, Microsoft requires an application access policy in many scenarios.

Typical flow:

1. Identify the app client ID.
2. Identify the target user object ID.
3. Connect to the Microsoft Teams / Skype for Business PowerShell environment as an admin.
4. Create a policy.
5. Grant the policy to the target user.
6. Wait for policy propagation.

Example commands:

```powershell
New-CsApplicationAccessPolicy -Identity "meeting-agent-policy" -AppIds "<app-id>" -Description "Meeting Agent access"
Grant-CsApplicationAccessPolicy -PolicyName "meeting-agent-policy" -Identity "<user-object-id>"
```

Notes:

- Policy propagation can take time.
- If you see a `Forbidden` response saying no application access policy exists, this is usually the missing step.

## 5. Update The Teams Manifest

The sample manifest already includes the calling flags.

Review:

- `app/integrations/teams/manifest.example.json`

Check these values before packaging:

- `botId`
- `supportsCalling`
- `supportsVideo`
- scopes: `personal`, `groupchat`, `team`
- developer URLs
- valid domains

If you use a custom host, add it to `validDomains`.

## 6. Wire The Webhook

Microsoft’s Teams calling flow uses a webhook for incoming call notifications.

This repo exposes:

- `POST /integrations/teams/calls/webhook`

Expected behavior:

- legacy or undecodable notifications are acknowledged so Teams can retry in the Graph protocol
- Graph-shaped notifications are accepted by the app

You should expose this route over HTTPS in any real tenant deployment.

## 7. Wire The Audio Stream Path

The repo includes a relay endpoint for live audio chunks:

- `POST /integrations/teams/media/audio`

This is intentionally an adapter point.

Your live media service or bot should push:

- PCM 16-bit mono audio
- 16 kHz sample rate
- base64-encoded chunks

The service can then:

- buffer chunks
- write a temporary WAV file
- transcribe the result locally
- send the transcript back through the shared analysis pipeline

This keeps the Teams-specific media code thin and puts the AI logic in one place.

## 8. Run The Local Backend

Start the API:

```bash
uvicorn app.main:app --reload
```

Check live status:

```http
GET /integrations/teams/live/status
```

Create a meeting through Graph:

```http
POST /integrations/teams/live/meetings
```

## 9. Local Smoke Test Checklist

Run these checks in order:

1. `GET /health`
2. `POST /analyze-meeting` with a sample audio file
3. `POST /integrations/teams/transcripts` with a sample transcript
4. `GET /search-memory?q=test`
5. `GET /integrations/teams/live/status`
6. `POST /integrations/teams/live/meetings` once Graph config is present
7. `POST /integrations/teams/calls/webhook` with a sample payload
8. `POST /integrations/teams/media/audio` with a small PCM chunk stream

## 10. What To Expect When It Is Working

After setup, the live Teams path should be able to:

- create or reference a Teams meeting through Graph
- receive incoming call notifications on the webhook
- accept audio chunks through the relay endpoint
- transcribe and analyze content through the shared pipeline

## 11. Practical Recommendation

If you are deciding between live media and transcript ingestion:

- use transcript ingestion for the first production version
- use live media only when you truly need in-meeting reactions
- keep the AI and memory logic shared across both paths

## Related Official Docs

- Microsoft Teams calls and meetings bot registration
- Microsoft Graph online meetings
- Microsoft Graph application access policy for online meetings
- Teams incoming call notifications
- Teams real-time media concepts

