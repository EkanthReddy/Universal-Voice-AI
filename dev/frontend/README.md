# Agent dashboard

React + TypeScript + Vite dashboard for Universal Voice AI.

```bash
npm install
npm run dev
```

The Vite development server runs on port 5173 and proxies `/api` and `/health` to the FastAPI service on port 8000. Start the backend separately from `../backend`.

Production build:

```bash
npm run build
```

The dashboard currently supports viewing, searching, filtering and creating agent configurations through the backend API. Call analytics, contacts, billing, authentication and browser voice are future milestones and are intentionally shown as unavailable rather than fabricated.
