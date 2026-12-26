FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY audit_signal.py knock.py checkpoints.py twin.py dispatch.py wire.py dialogue.py ai.py app.py memory.py story.py index.html ./
RUN mkdir -p /data && chown 10001 /data
ENV CHECKPOINT_DB=/data/games.sqlite3
USER 10001
EXPOSE 8000
CMD ["uvicorn","app:app","--host","0.0.0.0","--port","8000","--no-access-log"]
