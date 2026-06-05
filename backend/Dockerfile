FROM python:3.11-slim

WORKDIR /app

# Install build tools needed for bcrypt
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc libffi-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Verify bcrypt works
RUN python -c "import bcrypt; print('bcrypt OK:', bcrypt.__version__)"
RUN python -c "from passlib.context import CryptContext; c=CryptContext(schemes=['bcrypt']); print('passlib OK:', c.hash('test')[:7])"

COPY . .

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
