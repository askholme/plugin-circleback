# plugin-circleback

A [Stavrobot](https://stavrobot.ai) plugin that wraps the [Circleback](https://circleback.ai) meeting-notes API.

## Installation

Tell Stavrobot to install this plugin:

```
Install the plugin at <git-url>
```

## Authentication

Circleback uses OAuth 2.0 with PKCE. Because Stavrobot runs inside a Docker container with no local browser, authentication is a two-step flow:

**Step 1 — Start login:**

Ask Stavrobot to run the `circleback_login` tool. It will return an `authorize_url` and instructions. Open that URL in your browser and log in to Circleback.

**Step 2 — Complete login:**

After authenticating, your browser will be redirected to a `http://127.0.0.1:19876/...` URL (which will fail to load — that's expected). Copy the full URL from your browser's address bar and pass it to the `circleback_auth_callback` tool.

Once both steps complete, your tokens are saved to `config.json` and all other Circleback tools will work automatically.

## Tools

| Tool | Description |
|------|-------------|
| `circleback_login` | Starts the OAuth flow; returns a URL to open in your browser. |
| `circleback_auth_callback` | Completes the OAuth flow by exchanging the callback URL for tokens. |
| `search_meetings` | Search meetings by keyword and/or date range. |
| `read_meetings` | Read detailed meeting info, notes, and action items. |
| `search_transcripts` | Search transcript content by keyword. |
| `read_transcripts` | Read full transcripts for given meeting IDs. |
| `search_calendar` | Search calendar events by date range. |
| `search_emails` | Search emails with filter syntax (from:, to:, etc.). |
| `search_people` | Search people by name. |
| `search_companies` | Search companies by name or domain. |
