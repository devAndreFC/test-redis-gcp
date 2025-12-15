FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY . /app
ENV PORT=8000 WEB_CONCURRENCY=2 GUNICORN_TIMEOUT=120 GUNICORN_THREADS=4 KEEP_ALIVE=2
EXPOSE 8000
CMD ["bash", "-lc", "gunicorn core.wsgi:application --bind 0.0.0.0:$PORT --workers ${WEB_CONCURRENCY} --timeout ${GUNICORN_TIMEOUT} --worker-class gthread --threads ${GUNICORN_THREADS} --keep-alive ${KEEP_ALIVE}"]
