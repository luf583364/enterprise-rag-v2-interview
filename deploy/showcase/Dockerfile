FROM python:3.12-slim
WORKDIR /srv
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY apps/api/app apps/api/app
COPY apps/web/showcase/trade-sample.json apps/web/showcase/trade-sample.json
USER 1000:1000
EXPOSE 7860
CMD ["python", "-m", "uvicorn", "app.main:app", "--app-dir", "apps/api", "--host", "0.0.0.0", "--port", "7860", "--no-access-log"]
