FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir flask gunicorn psycopg2-binary
COPY app.py tracks.json ./
EXPOSE 5000
CMD ["gunicorn", "-b", "0.0.0.0:5000", "-w", "1", "app:app"]
