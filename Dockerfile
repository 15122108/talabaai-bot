FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# talabaai.db volume'da saqlanadi
RUN mkdir -p /data && chmod 777 /data
ENV DB_PATH=/data/talabaai.db

CMD ["python", "bot.py"]
