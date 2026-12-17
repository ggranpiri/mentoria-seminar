FROM node:24-slim AS client
WORKDIR /web
COPY web/package*.json ./
RUN npm ci --ignore-scripts --no-audit --no-fund
COPY web/ ./
RUN npm run build

FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY mentoria_api/*.py ./mentoria_api/
COPY --from=client /web/dist ./public
USER 10001:10001
EXPOSE 8000
CMD ["python", "-m", "http.server", "8000", "--directory", "public"]
