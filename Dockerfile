FROM python:3.12-slim

WORKDIR /app

RUN pip install pytest==9.2.0

COPY . .

CMD ["python", "-m", "pytest", "-v", "--junitxml=/app/reports/test-results.xml"]