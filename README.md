# AutoFigma-Plugins

AI-powered Figma plugin builder — describe an idea and 8 agents (Iris, Archie, Cody, Bruno, Tessa, Uma/Rex/Sage, Penny, Parker) build, test, review, and package it for the marketplace.

## Stack

- **Backend:** FastAPI, OpenRouter LLMs, Playwright, BeautifulSoup
- **Frontend:** Next.js dashboard
- **Infra:** Docker Compose

## Quick start

```bash
docker compose up --build
```

Backend: http://localhost:8000  
Frontend: `cd frontend && npm run dev` → http://localhost:3000

Copy `backend/.env.example` to `backend/.env` and set `OPENROUTER_API_KEY`.
