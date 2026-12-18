FROM python:3.12-slim
WORKDIR /app
COPY app.py .
ENV PYTHONUNBUFFERED=1 DB_PATH=/data/theories.db
CMD ["python", "app.py"]
