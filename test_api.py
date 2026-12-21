from pathlib import Path
from unittest.mock import Mock
import pytest
from fastapi.testclient import TestClient
import api

client = TestClient(api.app)


def test_health():
    assert client.get("/health").json()["status"] == "ok"


def test_invalid_image():
    assert client.post("/ocr", files={"file": b"invalid"}).status_code == 400


def test_image(monkeypatch):
    engine = Mock()
    engine.readtext.return_value = ["Счёт", "3500"]
    monkeypatch.setattr(api, "reader", lambda: engine)
    image = Path(__file__).with_name("example.png").read_bytes()
    assert client.post("/ocr", files={"file": image}).json()["text"] == "Счёт\n\n3500"


@pytest.mark.parametrize("task", list(api.TASKS))
def test_analysis(monkeypatch, task):
    model = Mock()
    model.tokenize.return_value = [1]
    model.return_value = {"choices": [{"text": " 3500 ", "finish_reason": "stop"}]}
    monkeypatch.setattr(api, "model", lambda: model)
    response = client.post("/analyze", json=dict(task=task, text="Сумма 3500", question="Сколько?"))
    assert response.json() == {"answer": "3500", "truncated": False}
    assert api.TASKS[task] in model.tokenize.call_args.args[0].decode()


@pytest.mark.parametrize("task,text", [("ask","документ"),("summary"," "),("wrong","текст")])
def test_bad_request(task, text):
    assert client.post("/analyze", json=dict(task=task, text=text)).status_code == 422


def test_context_limit(monkeypatch):
    model = Mock()
    model.tokenize.return_value = [1]*4096
    monkeypatch.setattr(api, "model", lambda: model)
    assert client.post("/analyze", json=dict(task="facts", text="документ")).status_code == 413
    model.assert_not_called()

def test_pdf(monkeypatch):
    engine = Mock()
    engine.readtext.side_effect = [["Первая"], [], ["Третья"]]
    monkeypatch.setattr(api, "reader", lambda: engine)
    data = Path(__file__).with_name("example.pdf").read_bytes()
    response = client.post("/ocr?previews=true", files={"file": data})
    assert response.status_code == 200
    doc = response.json()
    assert [p["text"] for p in doc["pages"]] == ["Первая", "", "Третья"]
    assert all(p["preview"] for p in doc["pages"])
    assert "Страница 3\nТретья" in doc["text"]


def test_bad_pdf():
    assert client.post("/ocr", files={"file": b"%PDF-1.4 broken"}).status_code == 400


def test_pdf_without_previews_at_page_limit(monkeypatch):
    monkeypatch.setattr(api, "MAX_PAGES", 3)
    engine = Mock()
    engine.readtext.side_effect = [["Счёт 125"], ["Счёт 126"], ["Счёт 127"]]
    monkeypatch.setattr(api, "reader", lambda: engine)
    data = Path(__file__).with_name("example.pdf").read_bytes()
    response = client.post("/ocr", files={"file": ("sample.pdf", data, "application/pdf")})
    assert response.status_code == 200
    assert response.json()["pages"] == [
        {"text": "Счёт 125"}, {"text": "Счёт 126"}, {"text": "Счёт 127"}
    ]


def test_oversized_pdf_rejected_before_rendering(monkeypatch):
    data = Path(__file__).with_name("example.pdf").read_bytes()
    monkeypatch.setattr(api, "LIMIT", len(data) - 1)
    document = Mock()
    monkeypatch.setattr(api.pdf, "PdfDocument", document)
    response = client.post("/ocr", files={"file": ("sample.pdf", data, "application/pdf")})
    assert response.status_code == 413
    document.assert_not_called()


def test_page_limit(monkeypatch):
    monkeypatch.setattr(api, "MAX_PAGES", 2)
    data = Path(__file__).with_name("example.pdf").read_bytes()
    assert client.post("/ocr", files={"file": data}).status_code == 413
