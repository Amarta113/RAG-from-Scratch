FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .

# Install system dependencies, Rust, and Python packages
RUN apt-get update && \
    apt-get install -y --no-install-recommends curl build-essential pkg-config libssl-dev && \
    curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y && \
    export PATH="/root/.cargo/bin:${PATH}" && \
    pip install --upgrade pip && \
    pip install --no-cache-dir --default-timeout=100 -r requirements.txt && \
    # Cleanup build dependencies and Rust
    apt-get purge -y --auto-remove curl build-essential pkg-config libssl-dev && \
    rm -rf /root/.cargo /root/.rustup /var/lib/apt/lists/*

COPY . .

EXPOSE 8000

CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8000" ]
