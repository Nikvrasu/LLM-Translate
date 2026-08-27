FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy all code
COPY . .

# Make the startup script executable
RUN chmod +x /app/start.sh

# Expose FastAPI and Streamlit ports
EXPOSE 8000
EXPOSE 8501

CMD ["/app/start.sh"]