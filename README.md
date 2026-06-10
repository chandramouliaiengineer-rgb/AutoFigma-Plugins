# Figma Plugin Builder — README

## What Is This?

An automated multi-agent system that takes a plain English idea and builds a complete, publish-ready Figma plugin in under 60 seconds. No coding required from the user. 8 specialized AI agents handle every step from idea to downloadable plugin.

---

## How It Works

You type an idea. The pipeline runs. You download a working plugin.

```
"A plugin that converts Figma frames to React components"
                          ↓
              8 agents run in sequence
                          ↓
        working .zip ready to load in Figma
```

---

## The 8 Agents

**Iris — Idea Analyst**
Takes your raw idea and produces a full Product Requirements Document. Defines the plugin name, tagline, target users, core features, complexity score, monetization strategy, and which Figma APIs will be needed. This is the foundation everything else builds on. Uses DeepSeek V3 via OpenRouter.

**Archie — System Architect**
Takes Iris's PRD and designs the complete technical blueprint before any code is written. Defines the file structure, how the main thread and UI thread communicate, which Figma APIs to call, all UI components needed, and every edge case with its handling strategy. Uses DeepSeek V3 via OpenRouter.

**Cody — Code Generator**
Takes Archie's technical spec and writes all the plugin source files. Generates production-ready TypeScript for the main thread and complete HTML/CSS/JS for the UI thread. Specialized in Design-to-Code plugins — React, Tailwind, HTML export. Uses DeepSeek V3 via OpenRouter with 6000 max tokens.

**Bruno — Build Engineer**
Takes Cody's source files, writes them to disk, and runs esbuild to bundle the TypeScript into a single `code.js` file that Figma can run. If the build fails, the error is sent back to Cody automatically for fixing. Uses esbuild running inside Docker.

**Tessa — Test Engineer**
Runs two layers of testing. First a file validation check — confirms all required files exist, manifest has correct fields, code.js has real content, ui.html has postMessage communication. Then launches a headless Chromium browser via Playwright, loads the plugin UI directly, checks all buttons and inputs work, takes screenshots at each step, and reports any console errors. Uses Playwright inside Docker.

**Uma, Rex, Sage — Review Panel**
Three reviewers running in parallel simultaneously. Uma reviews the UI — is it clean, usable, consistent, accessible. Rex reviews the code — quality, error handling, performance, best practices. Sage reviews security — permissions, network calls, data storage, privacy risks. All three return individual scores, then a combined score out of 100 is calculated. If below 75 the pipeline flags it. Uses Mistral Small via OpenRouter running in parallel threads.

**Penny — PDR Analyst**
Scrapes the live Figma community marketplace for real competitor plugins in the same category. Compares your plugin against them — what features they have that yours doesn't, what advantages yours has, what's missing for market readiness. Gives an overall score out of 10 and a single top recommendation. Uses DeepSeek V3 via OpenRouter plus Playwright for live scraping.

**Parker — Publish Packager**
Takes everything — the PRD, review scores, PDR analysis — and generates a complete Figma marketplace store listing. Writes the SEO-optimized full description, short description under 100 characters, tags, category, version, changelog, and a detailed AI image generation prompt for the cover art. Everything you need to publish is ready to copy-paste. Uses Mistral Small via OpenRouter.

---

## Tech Stack

**Frontend** — Next.js 14 with App Router and Tailwind CSS. Runs on port 3000. Shows the idea input, live agent progress, results dashboard with scores, store listing preview, and download button.

**Backend** — FastAPI (Python) running inside Docker on port 8000. Orchestrates all 8 agents in sequence, manages the SQLite database, handles file storage, and serves the plugin ZIP download.

**Agent Framework** — Direct Python functions orchestrated by the FastAPI endpoint. Each agent is an isolated module in `backend/agents/`. Parallel execution for the three reviewers using Python's ThreadPoolExecutor.

**LLM Provider** — OpenRouter as the single API gateway. Routes to different models per agent based on task requirements. One API key for everything.

**Models Used**
- DeepSeek V3 via OpenRouter — Iris, Archie, Cody, Penny (best for reasoning and code generation, $0.35 per million tokens)
- Mistral Small via OpenRouter — Uma, Rex, Sage, Parker (fast, cheap, good for focused review tasks)

**Build System** — esbuild installed directly in the Docker container. Bundles TypeScript plugin code in under 1 second.

**Testing** — Playwright with Chromium installed in the Docker container. Runs headless browser tests on the plugin UI and takes screenshots.

**Database** — SQLite running inside Docker. Stores every job with its full pipeline output — PRD, spec, generated code, build result, test results, review scores, PDR analysis, store listing. Persistent via Docker volume.

**File Storage** — Local `/builds` directory mounted into Docker. Each job gets its own folder with all plugin files plus screenshots. ZIPped on demand for download.

---

## Project Structure

```
figma-plugin-builder/
├── docker-compose.yml
├── frontend/
│   └── app/
│       └── page.tsx          ← entire UI
└── backend/
    ├── Dockerfile
    ├── requirements.txt
    ├── main.py               ← FastAPI app + all endpoints
    ├── database.py           ← SQLite models
    ├── builds/               ← generated plugins stored here
    ├── agents/
    │   ├── llm.py            ← OpenRouter client with retry logic
    │   ├── iris.py           ← Agent 1
    │   ├── archie.py         ← Agent 2
    │   ├── cody.py           ← Agent 3
    │   ├── bruno.py          ← Agent 4
    │   ├── tessa.py          ← Agent 5 (Playwright)
    │   ├── reviewers.py      ← Agents 6a, 6b, 6c (parallel)
    │   ├── penny.py          ← Agent 7
    │   └── parker.py         ← Agent 8
    └── scraper/
        └── figma_scraper.py  ← Live Figma marketplace scraper
```

---

## API Endpoints

`POST /analyze` — runs the full pipeline. Body: `{"idea": "your plugin idea"}`. Returns the complete pipeline output including job_id, PRD, spec, code, build result, test results, review scores, PDR analysis, and store listing.

`GET /job/{job_id}` — retrieves a previously run job from the database by its ID.

`GET /download/{job_id}` — downloads the built plugin as a ZIP file containing `code.js`, `ui.html`, and `manifest.json`. Load this into Figma Desktop to test.

`GET /` — health check. Returns running status and confirms API key is loaded.

---

## How to Run

```bash
# Start everything
docker-compose up --build

# Frontend (separate terminal)
cd frontend
npm run dev
```

Open `http://localhost:3000` — type your idea, click Build Plugin, download the ZIP.

---

## How to Test a Generated Plugin in Figma

1. Download the ZIP from the dashboard and unzip it
2. Open Figma Desktop and create a new design file
3. Main menu → Plugins → Development → Import plugin from manifest
4. Select the `manifest.json` from the unzipped folder
5. Design something on the canvas — frames, text layers, components
6. Main menu → Plugins → Development → your plugin name
7. Interact with the plugin and verify it works as expected

---

## How to Publish to Figma Marketplace

Parker generates everything you need. The process takes about 5 minutes:

1. Go to figma.com/community
2. Click Publish a resource
3. Upload `code.js`, `ui.html`, `manifest.json`
4. Copy Parker's store name, short description, full description, tags, and category
5. Generate a cover image using Parker's cover image prompt in any AI image tool
6. Submit for review — Figma typically approves within 2 to 5 business days

There is no automation for publishing. Figma has no public publish API. The manual step is intentional — it protects your Figma account from being flagged as a bot.

---

## Environment Variables

```
OPENROUTER_API_KEY      your OpenRouter API key
AGENT_1_PROVIDER        deepseek
AGENT_1_MODEL           deepseek/deepseek-chat
AGENT_3_PROVIDER        deepseek
AGENT_3_MODEL           deepseek/deepseek-chat
```

Full template in `backend/.env.example`

---

## What Each Phase Built

Phase 1 — Foundation. Iris, Archie, SQLite database, FastAPI endpoints, Docker setup, OpenRouter integration with retry logic.

Phase 2 — Full pipeline. Cody, Bruno, Tessa, Uma/Rex/Sage reviewers running in parallel, Penny, Parker, download endpoint, Next.js dashboard.

Phase 3 (current) — Live Figma marketplace scraping for Penny, Cody specialized in Design-to-Code plugins, improved error handling and JSON parsing.

Phase 4 (next) — User accounts, job history, Stripe payment integration, improved frontend dashboard with real-time agent progress.

---

## Known Limitations

Cody sometimes generates code with escape character issues in JSON — handled automatically by the regex cleaner in the response parser.

Playwright UI tests load the plugin HTML in isolation without the Figma sandbox — postMessage calls go nowhere in this context. This tests UI rendering only, not actual Figma API behavior.

Penny's competitor scraping depends on Figma's public community page structure — if Figma changes their HTML the scraper selectors may need updating.

Publishing always requires a manual click — Figma has no public API for this and browser automation risks account bans.
