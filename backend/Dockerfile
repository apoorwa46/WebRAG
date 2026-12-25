
FROM python:3.12-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies separately for better build caching
COPY requirements.txt .

RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy backend application
COPY app ./app

# Create persistent storage and model cache directories
RUN mkdir -p /app/storage /models

ENV PYTHONUNBUFFERED=1
ENV HF_HOME=/models/huggingface
ENV OLLAMA_URL=http://host.docker.internal:11434/api/chat
ENV OLLAMA_MODEL=qwen2.5:3b

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
