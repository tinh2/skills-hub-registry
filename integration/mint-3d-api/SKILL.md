---
name: mint-3d-api
description: Find free CC0 GLB 3D models or generate, review, convert, and download 3D models through the Mint Public API, with Credit-approval gates, bounded polling, and safe retry rules.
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

# Mint 3D API

Use this skill when a user wants a 3D model (GLB) for a game, web scene, or prototype and either wants a free stock model or explicitly wants Mint to generate one. Mint is a hosted 3D generation service; its REST API is documented at `https://docs.mint.gg/developers/api-overview` and its OpenAPI 3.1 contract is `https://api.mint.gg/openapi.json`.

The judgment this skill adds over the quickstart: try the free catalog before spending anything, never start paid work without an explicit Credit approval, treat every operation as asynchronous with several terminal states, and only retry mutations that are provably safe to repeat.

## What leaves your machine

Read this before running anything.

- **Free catalog lookups** send a plain `GET` to `https://mint.gg/free-3d-models/catalog.json`. No key, no prompt, no project data.
- **API calls** send your `MINT_API_KEY` as a Bearer token, plus the text prompt, optional reference image URLs, and any asset name you choose, to `https://api.mint.gg`. Mint stores generated assets in the Mint account that owns the key; they can appear in that account's Mint web app and MCP connections as well as the API.
- Nothing else is sent. Do not include source code, secrets, customer records, or file contents in prompts.

## Prerequisites

- `MINT_API_KEY` in the environment. The user creates a live key at Mint Platform (`https://platform.mint.gg/api-keys`) and can check it with the read-only `GET /v1/me`. Placeholder only in `.env.example`:

  ```bash
  MINT_API_KEY=your-mint-api-key
  ```

- Never print the key, put it in command-line arguments, commit it, or send it to any host other than `https://api.mint.gg`. Disable redirect following on API requests so the Authorization header is never forwarded to another origin.
- Call the API only from trusted server or CLI code, never from browser or mobile clients.

## Do not reroute existing integrations

If the project already loads 3D assets from another provider, a CDN, or local files, do not replace that path or change its base URLs or credential names. Add Mint as a separate, opt-in source and ask the user before wiring it into existing code.

## Step 1: Try the free catalog first (zero cost)

`https://mint.gg/free-3d-models/catalog.json` lists 9,000+ CC0 1.0 models (commercial use allowed, no attribution required). Each entry in `models[]` has `slug`, `name`, `description`, `category`, `style`, `glbBytes`, `triangles`, `dimensionsMeters`, and `downloadUrl`.

- The file is several MB. Fetch it once per session and cache it locally; do not re-fetch per query.
- Filter by `category`, `style`, and keyword matches on `name` and `description`. Prefer low `triangles` and `glbBytes` for web and mobile targets.
- Download the GLB from `downloadUrl`. Validate it before use: the response should be `model/gltf-binary` and the file should start with the ASCII magic bytes `glTF`.
- If a catalog model satisfies the request, stop here. No API key is needed.

## Step 2: Estimate cost before any paid generation

Generation spends Credits from the user's Mint account. Get a free estimate first:

```bash
curl -sS --max-redirs 0 https://api.mint.gg/v1/pricing:estimate \
  -H "Authorization: Bearer $MINT_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"operation":"model_generation","generationPreset":"standard"}'
```

Check the balance with `GET /v1/usage`. Treat `totalReserved`, `monthlyReserved`, and `topUpReserved` as pending Credits for accepted work, not settled spend.

Show the user the estimate and balance, and get explicit approval for this account, this action, and a Credit limit. Silence, an example, or a test run is not approval. `/v1/models:generate` has no spending-cap field, so enforce the ceiling in your code: compare the estimate to the approved limit before starting, and do not start if it is higher. (`/v1/modeler:generate` does accept `maxCredits`; pass the ceiling there when you use that route.)

## Step 3: Start the generation

```bash
curl -sS --max-redirs 0 -D headers.txt https://api.mint.gg/v1/models:generate \
  -H "Authorization: Bearer $MINT_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $RETRY_KEY" \
  -d '{"prompt":"Low-poly stylized oak tree with mossy roots","generationPreset":"standard"}'
```

- `generationPreset` is `fast` (iteration), `standard` (default), or `production` (highest quality).
- Omit `generationMode` for the default `auto` flow. Use `review` only when the user wants to inspect a Preview before the final stage.
- Use one `imageUrl` or 2–8 `sourceImages` as references, never both.
- Read exact fields for other asset types (worlds, asset packs, materials) from the OpenAPI contract instead of guessing.
- Save the operation ID and the `Location` header. When the operation creates an asset, its type and ID are in `operation.resource`; persist the asset ID, not the operation ID or a download URL, as the asset's identity.

## Step 4: Poll with a bound

Poll `GET /v1/operations/{operationId}`. Start near 2 seconds, back off exponentially with jitter, cap the interval around 15 seconds, and set one overall deadline for the job. Honor `Retry-After`.

| Status | Action |
| --- | --- |
| `queued`, `running` | Keep polling. An operation can stay `running` briefly while its Credit reservation settles. |
| `preview_ready` | Stop. Ask the user to approve (`POST /v1/operations/{id}:approve`, no body) or revise (`:revise` with concrete `feedback`). Never treat silence as approval. |
| `billing_required` | Stop. Show required and available Credits and `billing.actionUrl`. After the user resolves billing, call `POST /v1/operations/{id}:resume` if a Preview or intermediate resource exists; otherwise retry the original request with the same `Idempotency-Key`. Do not start substitute paid work. |
| `succeeded` | Retrieve files (Step 5). |
| `partially_succeeded` | Keep successful outputs, report the failed items, retry only supported failed items. |
| `failed` | Read the problem response; use an explicit retry route only with the user's agreement. |
| `canceled` | Stop. Do not restart silently. |

## Step 5: Retrieve and convert

- Discover files with `GET /v1/assets/model/{modelId}/artifact-manifest`. It returns filenames, MIME types, sizes, and download URLs. Do not construct file URLs yourself; refresh the manifest if a URL expires.
- Convert an account-owned model with `POST /v1/models/{modelId}:convert` and a body of `{"targetFormats":["fbx","obj","stl","usdz"]}` (only the formats requested). Conversion is paid work and needs the same approval as Step 2.
- Validate downloaded GLBs as in Step 1 before handing them to a renderer.

## Failure modes and retry classification

| Failure | Retry? | What to do |
| --- | --- | --- |
| `401` | No | Ask the user to verify or rotate the key, without revealing it. |
| `400`/`422` validation | No | Parse the `errors` array, fix every listed `path`, then resend. Unchanged input will fail again. |
| `402` or insufficient Credits | No | Show `/v1/usage` and the billing action. Wait for the user. |
| `409` conflict | No | Usually work already in progress or done (for example `model-optimization-in-progress`). Read the problem `type`; do not loop. |
| `429` | Yes | Wait for `Retry-After`, then back off with jitter. Limits are shared across all keys on the account (600 requests/minute; 30 paid-work starts/minute). |
| `5xx` or network error on a `GET` | Yes | Bounded exponential backoff. |
| `5xx` or network error on a mutation | Only with a key | Retry only if the first attempt carried a caller-generated `Idempotency-Key`; reuse that exact key and body. If the first attempt had no key, do not retry automatically, because a second paid operation may start. |

Generate the `Idempotency-Key` once, before the first attempt, and reuse it only for retries of that same request. The same key with a changed body returns a conflict.

Log `X-Request-Id`, operation IDs, asset IDs, HTTP status, and the problem `type` for support. Never log the API key.

## Unattended runs

When running without a human in the loop, this skill may search the free catalog and read `/v1/usage` and `/v1/pricing:estimate`. It must not start generation, approval, revision, retry, conversion, or any other Credit-spending action unless the user set an explicit opt-in and Credit ceiling beforehand.

## Uninstall

This skill installs no packages. Remove it by deleting the skill directory, and revoke the API key at Mint Platform if it is no longer needed.

---

Maintained by Mint (mint.gg), the operator of the API described here.
