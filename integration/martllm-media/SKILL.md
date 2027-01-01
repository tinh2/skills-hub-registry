---
name: martllm-media
description: "Find a picture, video, music or speech model on MartLLM, read the options it takes, and price one request with a keyless public MCP or REST lookup before anything paid runs. Use when the user asks which model can make a video, picture, song or voice-over, what one clip or picture would cost, what options a model accepts (length, resolution, aspect ratio, first frame), or wants a request checked and quoted before a paid generation. Never quotes a price or model list from memory."
version: "1.0.0"
category: integration
platforms:
  - CLAUDE_CODE
  - CODEX_CLI
  - CURSOR
permissions:
  - network
  - api
---

# MartLLM media models

MartLLM (martllm.com) is a hosted marketplace where third-party sellers serve image, video, music, speech and chat models through one API and one prepaid balance. Prices, model lists and option schemas change often, so never answer a price, a model's options or availability from memory. Call the live lookup tools first and answer from what they return.

Affiliation: this skill was written by MartLLM. It is a vendor skill and says so in the PR description.

## Data flow disclosure

Read this before the first call:

| Interface | What leaves the machine | What comes back |
| --- | --- | --- |
| Keyless MCP `https://api.martllm.com/mcp/public` | model type, search words, model id, and for a quote the prompt plus request options (length, resolution, aspect ratio, size, count, an image URL the user chose) | model list, options schema, price quote |
| REST `GET https://api.martllm.com/v1/models` and `/v1/models/{id}` | model id only | model list with prices |
| Signed-in MCP `https://api.martllm.com/mcp/connect` or `MARTLLM_API_KEY` | the generation request and its options | job id, status, output |

Lookups contact MartLLM, a third-party service. Before the first lookup, say so and get the user's go-ahead unless the user or platform has already allowed it. Send only what the tool needs. Never send names, contact details, conversation history, local files or anything the request does not need. Never ask for an API key in chat, never read credential files, and never put a key in a URL, tool argument or answer. For paid calls the key stays in the `MARTLLM_API_KEY` environment variable or in the user's own signed-in MCP connector.

## Do not reconfigure existing integrations

This skill must not change the user's existing base URL, API endpoint, credential name, model provider or payment processor. It only reads MartLLM's catalog and, when the user asks for a specific job, runs that job through MartLLM's own connection. If the user already has a working provider for the same job, keep it.

## Interfaces

**1. Keyless MCP server (read-only, no account)**: `https://api.martllm.com/mcp/public`, streamable HTTP, JSON-RPC 2.0 through a configured MCP client. Nothing is made, held or charged here.

| Tool | Arguments | Use for |
| --- | --- | --- |
| `list_models` | `type` (chat, image, video, music, speech, transcription), `search`, `limit`, `offset` | Find models by kind or name, with their price and `page_url` |
| `get_model` | `model` (id) | One model: price, what it makes, the JSON Schema of the options it accepts |
| `quote` | `model`, `prompt`, plus options such as `duration_seconds`, `resolution`, `aspect_ratio`, `size`, `n`, `image_url`, `end_image_url` | Price one image, video, music or text-to-speech request and get the corrected request back |

Check each result for an error before reading it. A `quote` answer gives `cost_usd` (the price at the offer it goes to now), `max_cost_usd` (what is held while it runs) and `corrected_request`. Report both figures, and use the corrected request, not the original one.

**2. REST fallback (no key)**: `GET https://api.martllm.com/v1/models` lists every model with its price; `GET https://api.martllm.com/v1/models/{id}` returns one. The REST quote route needs a key, so use the MCP `quote` tool for keyless prices.

**3. Docs**: `https://martllm.com/llms.txt` (full index) and `https://martllm.com/docs/mcp`.

## Workflow

1. **Find the model.** `list_models` with the type (and a search word if the user named a model family). When several fit, show a short table: model, what it makes, price unit, page link. Do not rank by quality you cannot see in the data.
2. **Read its options.** `get_model` on the chosen id. Ask only for the options the request still needs (for example the length, the aspect ratio, or a first frame for image-to-video).
3. **Price the request.** `quote` with the prompt and options. Give the user `cost_usd` and `max_cost_usd`, plus what the tool corrected (an option changed or dropped). For several clips, quote one and multiply, and say that you did.
4. **Stop before anything is paid.** This skill never makes anything on its own. If the user wants the job run, see "Making it" below.

## Failure modes and retry classification

- **Transport error, timeout or HTTP 5xx on a lookup**: retry once, then fall back to the REST endpoint for models. Never fill a missing price from memory.
- **HTTP 400 or a validation error on `quote`**: do not retry the same payload. Read the tool's error, fix the named option from `get_model`'s schema, or ask the user for the missing value.
- **HTTP 401 or 403 on a signed-in call**: the user's key or connector is missing, expired or not authorized for that model. Stop and tell the user; do not retry with another credential and do not switch providers.
- **HTTP 429**: wait the time the response names before one retry; do not loop.
- **Job status failed after a paid start**: report the status and cost shown by `get_job`. A failed request that never started answering is not billed, but do not start a new job without the user asking.
- **Price changed between quote and start**: use `max_cost_usd` from the fresh quote as the request's `max_cost`. If the new quote is higher than what the user agreed to, stop and ask again.

## Making it (only when the user asks for that exact job)

Making a picture, video, song or voice-over is paid from the user's own prepaid MartLLM balance. It goes through the signed-in MCP connector `https://api.martllm.com/mcp/connect`, which the user adds in their assistant's connector settings and signs in to themselves (tools such as `generate_image`, `edit_image`, `start_video`, `start_music`, `get_job`). Installing or adding that connector is an explicit step the user approves; removing it in the same settings disables it.

Before starting a paid job: repeat the model, the options and the quoted price, and get a clear yes for that job. Send `max_cost_usd` from the quote as the request's `max_cost` so the job is never billed above it. Never start a job, retry it at a higher cost, or start extra variations without the user asking.

## Answer rules

- Quote prices exactly as the tools return them, in US dollars, with their unit (per second, per picture, per request). Never round a price into a promise, and never quote an old price from earlier in the conversation without checking it again.
- If a tool is down or a field is missing, say so and try the REST fallback. Never fill the gap from memory.
- Link the model's `page_url` (or `https://martllm.com/models?ref=agent:skills-hub-registry` for a list) so the user can check it.
