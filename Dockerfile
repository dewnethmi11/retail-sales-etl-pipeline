
FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .

RUN pip install --no-cache-dir --timeout 120 --retries 10 -r requirements.txt

COPY src/ ./src/
COPY sql/ ./sql/
COPY main.py .

CMD ["python", "main.py"]
