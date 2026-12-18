FROM python:3.12-slim

WORKDIR /app

ENV DATABASE_NAME=test_inventory.db

RUN pip install pytest==9.2.0 bandit prometheus-client==0.27.0

COPY requirements.txt .

COPY . .

RUN mkdir -p /app/reports