# ==========================================
# Stage 1: Build Frontend (Node.js)
# ==========================================
FROM node:20-slim AS frontend-builder

WORKDIR /app/frontend

# Copy dependency configs and install node_modules
COPY frontend/package*.json ./
RUN npm install

# Copy frontend source code and build
COPY frontend/ ./
RUN npm run build

# ==========================================
# Stage 2: Serve with FastAPI Backend (Python)
# ==========================================
FROM python:3.11-slim

# Install uv package manager
RUN pip install uv

WORKDIR /app

# Copy python dependency configs and install
COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --frozen --no-dev

# Copy backend code
COPY backend /app/backend

# Copy static frontend build output from Stage 1 into backend static directory
COPY --from=frontend-builder /app/frontend/dist /app/frontend/dist

EXPOSE 8000

# Run FastAPI backend using Uvicorn
CMD ["uv", "run", "uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
