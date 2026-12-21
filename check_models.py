"""Manual integration check with actual model weights, outside CI."""
from pathlib import Path
from fastapi.testclient import TestClient
from api import app

with TestClient(app) as client:
    image = Path(__file__).with_name("example.png").read_bytes()
    result = client.post("/ocr", files={"file": ("example.png", image, "image/png")})
    print(result.text, flush=True)
    result.raise_for_status()
    text = result.json()["text"]
    assert "3500" in text, "OCR did not read the amount"
    result = client.post("/analyze", json={
        "text": text, "task": "ask", "question": "Какая сумма указана в счёте?"
    })
    print(result.text, flush=True)
    result.raise_for_status()
    assert "3500" in "".join(result.json()["answer"].split()), "Check generated answer"
