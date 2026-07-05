FROM python:3.12-slim

# Install ffmpeg (needed by yt-dlp for merging video+audio)
RUN apt-get update && apt-get install -y ffmpeg && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Create downloads folder
RUN mkdir -p downloads

EXPOSE 5000

CMD ["python", "run.py"]
