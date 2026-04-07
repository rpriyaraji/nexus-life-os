FROM python:3.11-slim

RUN apt-get update && apt-get install -y ca-certificates && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY toolbox ./
RUN chmod +x toolbox
# Copy tools config
COPY tools.yaml ./
# Install Python deps
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy agent
COPY nexus_agent/ ./nexus_agent/
COPY .env ./

# Copy startup script
COPY start.sh ./
RUN chmod +x start.sh

EXPOSE 8080

CMD ["/app/start.sh"]
