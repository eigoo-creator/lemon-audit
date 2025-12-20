FROM python:3.11-slim
WORKDIR /app
COPY backend/ ./backend/
CMD ["python", "-u", "backend/harvester.py"]
