FROM python:3.11-slim

# Avoid writing .pyc files and enable unbuffered output
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PORT=8000

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend application and database
COPY . .

# Expose port (Cloud Run defaults to 8080, local/docker defaults to 8000)
EXPOSE 8000

# Run FastAPI engine with uvicorn
CMD exec uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}
