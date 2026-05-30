FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PORT=7000

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN python scripts/make_figures.py && python scripts/train_models.py

EXPOSE 7000

CMD ["sh", "-c", "uvicorn app:app --host 0.0.0.0 --port ${PORT:-7000}"]
