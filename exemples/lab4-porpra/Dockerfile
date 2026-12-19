FROM python:3.14-slim
RUN pip install --no-cache-dir "psycopg[binary]==3.3.2" && useradd --no-create-home app
WORKDIR /app
COPY *.py ./
USER app
