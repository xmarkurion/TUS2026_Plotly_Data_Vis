FROM python:3.11-slim

WORKDIR /app

# install build deps and pip install requirements
COPY requirements.txt .
RUN pip install --upgrade pip && pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PYTHONUNBUFFERED=1
EXPOSE 8050

# Use gunicorn to serve the Dash app via the Flask server object
CMD ["gunicorn", "app:server", "--bind", "0.0.0.0:8050", "--workers", "1"]
