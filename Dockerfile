FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 HF_HOME=/models/hf EASYOCR_MODULE_PATH=/models/ocr
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 libglib2.0-0 libgl1 build-essential cmake && rm -rf /var/lib/apt/lists/*
COPY base.txt requirements.txt ./
RUN pip install --no-cache-dir torch torchvision --index-url https://download.pytorch.org/whl/cpu && pip install --no-cache-dir -r requirements.txt
COPY api.py ui.py ./
CMD ["python","-m","uvicorn","api:app","--host","0.0.0.0"]
COPY example.pdf ./
COPY .streamlit/ .streamlit/
