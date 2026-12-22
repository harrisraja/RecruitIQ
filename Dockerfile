FROM node:22-bookworm-slim AS web
WORKDIR /web
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/src ./src
COPY frontend/index.html frontend/vite.config.js ./
RUN npm run build

FROM python:3.11-slim
WORKDIR /app/backend
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd -m recruit && chown recruit /app/backend
COPY backend/*.py ./
COPY backend/ai/*.py ./ai/
COPY --from=web /web/dist /app/frontend/dist
ENV RECRUIT_DEMO=1 PYTHONDONTWRITEBYTECODE=1
USER recruit
CMD ["sh", "-c", "exec uvicorn main:app --host 0.0.0.0 --port ${PORT:-8080}"]
