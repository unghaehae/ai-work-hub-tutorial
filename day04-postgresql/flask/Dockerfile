FROM python:3.13-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
COPY app ./app
COPY tests ./tests

ENV APP_BIND_HOST=0.0.0.0
ENV APP_CONTAINER_PORT=5000
ENV PYTHONUNBUFFERED=1
EXPOSE 5000
CMD ["python", "app.py"]
