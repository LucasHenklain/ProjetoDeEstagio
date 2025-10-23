# ===== STAGE 1: BUILD FRONTEND =====
FROM node:20.13.1 AS builder
WORKDIR /frontend

# Copiar código do frontend
COPY ./stock-harmony-90 /frontend

# Instalar pnpm e dependências do frontend
RUN npm config set strict-ssl false
RUN npm install

# Construir o frontend
RUN npm run build

# ===== STAGE 2: FRONTEND =====
FROM node:20.13.1 AS frontend
WORKDIR /frontend

# Copiar arquivos de build do frontend
COPY --from=builder /frontend/dist ./build
COPY ./stock-harmony-90/.env* ./

# Configurar o ambiente e expor porta
ENV NODE_ENV=production
EXPOSE 8080

# Servir o frontend
CMD ["npx", "serve", "-s", "build"]

FROM python:3.12.10-slim AS backend

WORKDIR /app

# Cria a virtualenv
RUN python -m venv /app/venv

# Instala dependências
COPY ./stock_dashboard_backend/requirements.txt ./requirements.txt
RUN /app/venv/bin/pip install --no-cache-dir -r requirements.txt

# Copia o código
COPY ./stock_dashboard_backend /app

# Expondo porta
EXPOSE 5001

# Executa o main dentro de /src
CMD ["/app/venv/bin/python", "src/main.py"]
