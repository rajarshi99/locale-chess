# ==========================================
# Stage 1: Build Frontend (Node.js 22)
# ==========================================
FROM node:22-slim AS frontend-builder

WORKDIR /app/frontend

# Copy dependency configs and install package dependencies
COPY frontend/package*.json ./
RUN npm install

# Copy frontend source code and compile Vite build
COPY frontend/ ./
RUN npm run build

# ==========================================
# Stage 2: Serve with FastAPI Backend (Python 3.12)
# ==========================================
FROM python:3.12-slim

# Pin uv version to match your local setup (0.10.8)
COPY --from=ghcr.io/astral-sh/uv:0.10.8 /uv /uvx /bin/

WORKDIR /app

# Copy dependency lockfiles and sync Python virtualenv
COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --frozen --no-dev

# Copy backend source code
COPY backend /app/backend

# Copy compiled static frontend output into backend static assets folder
COPY --from=frontend-builder /app/frontend/dist /app/frontend/dist

# Expose internal port
EXPOSE 8000

# Execute Uvicorn server via uv environment
CMD ["uv", "run", "uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
