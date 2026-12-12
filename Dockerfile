FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml .
RUN mkdir -p src/voice_agent && touch src/voice_agent/__init__.py
RUN pip install --no-cache-dir -e '.[dev]'
RUN apt-get update && apt-get install -y --no-install-recommends espeak-ng git \
    && rm -rf /var/lib/apt/lists/*
COPY . .
EXPOSE 7860
CMD ["voice-agent", "web", "--host", "0.0.0.0", "--port", "7860"]
