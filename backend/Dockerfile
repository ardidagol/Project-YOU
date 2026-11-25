FROM python:3.11-slim

# Install dependensi sistem: ffmpeg untuk pemrosesan video, libpq untuk postgres, dan curl
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    libpq-dev \
    gcc \
    curl \
    iputils-ping \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Salin dan pasang paket requirements python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Salin source code backend
COPY . .

# Buat folder upload
RUN mkdir -p uploads/videos uploads/clips uploads/snapshots

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
