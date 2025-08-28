FROM python:3.11-slim

WORKDIR /app

# System deps for MySQL client (we'll add SQLAlchemy later)
RUN apt-get update && apt-get install -y build-essential default-libmysqlclient-dev gcc && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000
