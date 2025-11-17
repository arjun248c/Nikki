FROM python:3.9-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    nmap \
    dnsutils \
    net-tools \
    curl \
    wget \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY src/ ./src/
COPY . .

# Create non-root user for security
RUN useradd -m -u 1000 securitybot && chown -R securitybot:securitybot /app
USER securitybot

EXPOSE 8080

CMD ["python", "src/advanced_security_bot.py"]