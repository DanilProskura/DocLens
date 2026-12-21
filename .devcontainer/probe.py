"""Exercise the running server without loading a second copy of the models."""
from pathlib import Path
import requests

url = "http://127.0.0.1:8000"
image = Path(__file__).resolve().parents[1] / "example.png"
with image.open("rb") as f:
    response = requests.post(url + "/ocr", files={"file": f}, timeout=(5, 900))
response.raise_for_status()
text = response.json()["text"]
print("EasyOCR:", text)
if "3500" not in text:
    raise ValueError("Unexpected OCR result")
response = requests.post(url + "/analyze", json={
    "task": "ask", "text": text, "question": "Какая сумма указана в счёте?"
}, timeout=(5, 1800))
response.raise_for_status()
answer = response.json()["answer"]
print("YandexGPT:", answer)
if "3500" not in "".join(answer.split()):
    raise ValueError("Unexpected model answer")
print("OK")
