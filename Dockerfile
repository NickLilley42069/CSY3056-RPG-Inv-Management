FROM python:3.12-slim

WORKDIR /app

RUN pip install pytest==9.2.0

COPY . .

RUN mkdir -p /app/reports

CMD ["python", "-m", "pytest", "-v"]