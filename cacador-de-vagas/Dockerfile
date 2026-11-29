FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    VAGAS_DB=/data/vagas.db

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY server.py .

# Banco fica em /data (volume), assim as vagas sobrevivem ao container
RUN mkdir /data
VOLUME /data

# Transporte stdio: o container precisa rodar com "docker run -i"
CMD ["python", "server.py"]
