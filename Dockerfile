# BioSeq su MAFFT ir HMMER – veikia vienodai Linux, macOS ir Windows
FROM python:3.13-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends mafft hmmer \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY bioseq_project/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY bioseq_project/ .

ENV PYTHONUNBUFFERED=1 \
    BIOSEQ_MEDIA_ROOT=/data/media

EXPOSE 8000
CMD ["sh", "-c", "python manage.py migrate && python manage.py runserver 0.0.0.0:8000"]
