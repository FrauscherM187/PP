FROM python:3.11-slim

# System deps für opencv und pyserial
RUN apt-get update && apt-get install -y --no-install-recommends \
    iputils-ping \
    libgl1 \
    libglib2.0-0 \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Erst nur requirements -> Docker-Cache nutzen
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Dann Code
COPY app ./app

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
