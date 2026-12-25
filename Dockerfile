FROM node:22-alpine AS web
WORKDIR /web
COPY web/package*.json ./
# shortcut: commit package-lock.json after the first install and switch to `npm ci`.
RUN npm install
COPY web/ .
RUN npm run build

FROM python:3.12-slim
WORKDIR /srv
COPY backend/ .
RUN pip install --no-cache-dir .
COPY --from=web /web/dist ./static
USER 1000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
