FROM python:3.12-slim

WORKDIR /app

COPY backend/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY analytics /app/analytics
COPY backend /app/backend
COPY config /app/config
COPY database /app/database
COPY simulator /app/simulator
COPY data/digital_twin.db /app/data/digital_twin.db

ENV DIGITAL_TWIN_DATABASE_PATH=/app/data/digital_twin.db
ENV DIGITAL_TWIN_CONFIG_PATH=/app/config/house.yaml
ENV DIGITAL_TWIN_CORS_ORIGINS=http://localhost:8080,http://127.0.0.1:8080
ENV PYTHONUNBUFFERED=1

EXPOSE 8000

CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
