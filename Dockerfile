FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ARG EMAIL
ARG PASSWORD
ARG GROQ_API_KEY
ARG CHECK_INTERVAL

ENV EMAIL=${EMAIL}
ENV PASSWORD=${PASSWORD}
ENV GROQ_API_KEY=${GROQ_API_KEY}
ENV CHECK_INTERVAL=${CHECK_INTERVAL}

CMD ["python", "main.py"]