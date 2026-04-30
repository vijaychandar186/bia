# bia — Frontend Dashboard

React Router 7 SPA dashboard for the eBay Advertising Effectiveness analysis.
Built with shadcn/ui, Tailwind CSS 4, Recharts, and Bun.

## Stack

| Tool | Role |
|---|---|
| [React Router 7](https://reactrouter.com/) | SPA framework (`ssr: false`) |
| [shadcn/ui](https://ui.shadcn.com/) | Component library |
| [Tailwind CSS 4](https://tailwindcss.com/) | Styling |
| [Recharts](https://recharts.org/) | Revenue time-series chart |
| [Bun](https://bun.sh/) | Runtime, package manager |
| [Turborepo](https://turbo.build/) | Monorepo build orchestration |

## Structure

```
apps/
  web/                  # Main dashboard app
    app/
      routes/
        home.tsx        # Dashboard page (fetches from Python API)
      root.tsx          # App shell
    vite.config.ts      # Vite + dev proxy to API (:8000)
    react-router.config.ts
packages/
  ui/                   # Shared shadcn/ui component library
    src/components/     # Card, Badge, Table, ...
    globals.css         # Tailwind base styles
```

## Local development

```bash
# From repo root — start the Python API first
uv run uvicorn api:app --reload --port 8000

# Then in a second terminal
cd frontend
bun install
bun dev          # → http://localhost:5173
```

The Vite dev server proxies `/api/*` → `http://localhost:8000` automatically.

## Adding shadcn/ui components

Run from the `apps/web` directory:

```bash
bunx shadcn@latest add <component>
```

Components are placed in `packages/ui/src/components/` and re-exported via `@workspace/ui/components/<name>`.

## Production build (Docker)

```bash
# From repo root
docker compose up --build
# → http://localhost  (nginx reverse proxy)
```

The Dockerfile uses a two-stage build:
1. **deps** (`oven/bun`) — installs dependencies from `bun.lock`
2. **build** (`node:22-alpine`) — runs `react-router build` with Node.js (avoids Bun's `react-dom/server.bun.js` shim)
3. **runner** (`nginx:1.27-alpine`) — serves the static `build/client/` output

## API endpoints consumed

| Endpoint | Used by |
|---|---|
| `GET /api/treatment-period` | Treatment window stat card |
| `GET /api/summary` | Mean Revenue × Group × Period table |
| `GET /api/revenue-timeseries` | Line chart |
| `GET /api/regressions` | Parts C–F regression cards |
