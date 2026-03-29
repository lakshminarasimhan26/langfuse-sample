# 🪢 Langfuse + PostgreSQL + Docker Setup

Langfuse is an open-source LLM observability platform. This guide sets it up locally using Docker with PostgreSQL, and connects it to a local Ollama model.

---

## Prerequisites

| Tool | Purpose |
|------|---------|
| Docker + Docker Compose | Run Langfuse & Postgres containers |
| Python 3.9+ | Run the integration script |
| [Ollama](https://ollama.com) | Serve LLMs locally |

---

## Step 1 — Create the Docker Compose File

Create a file named `docker-compose.yml`:

```yaml
version: "3.9"

services:
  postgres:
    image: postgres:15
    container_name: langfuse_postgres
    environment:
      POSTGRES_USER: langfuse
      POSTGRES_PASSWORD: langfuse
      POSTGRES_DB: langfuse
    ports:
      - "5432:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U langfuse"]
      interval: 5s
      timeout: 5s
      retries: 5

  langfuse:
    image: langfuse/langfuse:latest
    container_name: langfuse_app
    depends_on:
      postgres:
        condition: service_healthy
    ports:
      - "3000:3000"
    environment:
      DATABASE_URL: postgresql://langfuse:langfuse@postgres:5432/langfuse
      NEXTAUTH_SECRET: supersecretkey123
      SALT: saltvalue123
      NEXTAUTH_URL: http://localhost:3000
      TELEMETRY_ENABLED: "false"

volumes:
  pgdata:
```

---

## Step 2 — Start the Containers

```bash
docker compose up -d
```

Wait ~15 seconds for Postgres to initialize and Langfuse to start.

---

## Step 3 — Verify Containers are Running

```bash
docker compose ps
```

Both `langfuse_postgres` and `langfuse_app` should show status `Up`.

Check logs if anything looks wrong:

```bash
docker compose logs langfuse --follow
```

---

## Step 4 — Create Your Langfuse Account

1. Open **http://localhost:3000** in your browser
2. Click **Sign Up** and create an account (stored locally in Postgres)
3. Create a new **Project**
4. Go to **Settings → API Keys** and generate a key pair
5. Note down your `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY`

---

## Step 5 — Pull a Model with Ollama

```bash
# Pull a lightweight model (swap for any model you prefer)
ollama pull llama3.2
```

Confirm it's running:

```bash
ollama list
```

---

## Step 6 — Install Python Dependencies

```bash
pip install langfuse openai
```

> The `openai` package is used because Ollama exposes an OpenAI-compatible API endpoint.

---

## Step 7 — Set Environment Variables

```bash
export LANGFUSE_PUBLIC_KEY="pk-lf-..."
export LANGFUSE_SECRET_KEY="sk-lf-..."
export LANGFUSE_HOST="http://localhost:3000"
```

Or create a `.env` file:

```env
LANGFUSE_PUBLIC_KEY=pk-lf-...
LANGFUSE_SECRET_KEY=sk-lf-...
LANGFUSE_HOST=http://localhost:3000
```

---

## Step 8 — Run the Integration Script

```bash
python ollama_langfuse.py
```

Then go to **http://localhost:3000** → your project → **Traces** to see the logged call.

---

## Stopping & Cleanup

```bash
# Stop containers (data is preserved in volume)
docker compose down

# Stop and delete all data
docker compose down -v
```

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| Port 3000 in use | Change `"3000:3000"` to `"3001:3000"` in compose file |
| Langfuse not starting | Run `docker compose logs langfuse` to inspect |
| Traces not showing | Flush manually: call `langfuse.flush()` at end of script |
| Ollama connection refused | Ensure `ollama serve` is running on port 11434 |