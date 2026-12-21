import os
import requests
import streamlit as st

st.set_page_config(page_title="DocLens · Документы", layout="wide")
url = os.getenv("API_URL", "http://127.0.0.1:8000")
s = st.session_state


def post(path, **kwargs):
    try:
        r = requests.post(url + path, timeout=(10, 1800), **kwargs)
        data = r.json()
        if r.ok:
            return data
        error = data.get("detail")
        st.error(error if isinstance(error, str) else "Проверьте длину текста и вопрос.")
    except requests.RequestException:
        st.error("Нет ответа от FastAPI. Проверьте запуск сервера.")
    st.stop()


def clear():
    s.pop("result", None)


def reset():
    clear()
    s.pages = [{"text": ""}]
    s.page = 1
    s.editor = ""
    s.question = ""
    s.scope = "Эта страница"


def switch():
    clear()
    s.editor = s.pages[s.page - 1]["text"]


def edit():
    s.pages[s.page - 1]["text"] = s.editor
    clear()


def joined():
    return "\n\n".join(f"Страница {i}\n{p['text']}" for i, p in enumerate(s.pages, 1))


if "pages" not in s:
    reset()

st.html("""
<style>
.block-container{max-width:1280px;padding-top:4.2rem;padding-bottom:3rem}
[data-testid="stHeader"]{background:transparent}
[data-testid="stVerticalBlockBorderWrapper"],[data-testid="stLayoutWrapper"]:has(>div>div[data-testid="stVerticalBlock"]){border-radius:18px}
.st-key-paper,.st-key-notes,.st-key-tools{background:white;border-radius:18px;box-shadow:0 4px 16px #17324708}
.st-key-paper,.st-key-notes,.st-key-tools{padding:1.25rem}
[data-testid="stFileUploaderDropzone"]{border:1px dashed #91aaa9;background:#f1f8f6}
textarea{line-height:1.6!important}
button{border-radius:10px!important}
.brand{display:flex;align-items:center;gap:12px;margin-bottom:12px}
.logo{background:#08776d;color:white;padding:8px;border-radius:13px;display:flex}
.name{font-size:26px;font-weight:750;letter-spacing:-1px}
.tag{margin-left:auto;color:#456271;font-size:13px}
.head{font-weight:680;font-size:20px;letter-spacing:-.4px;margin-bottom:4px}
.num{color:#08776d;background:#e2f5ee;padding:5px 8px;font-size:13px;border-radius:8px;vertical-align:middle;margin-right:10px}
@media(max-width:600px){.tag{display:none}.block-container{padding-inline:1rem}}
</style>
<div class="brand"><div class="logo"><svg width="26" height="26" viewBox="0 0 26 26" fill="none" stroke="white" stroke-width="2" stroke-linecap="round"><path d="M5 21H3V3h14v4M7 8h6M7 12h3"/><circle cx="16" cy="16" r="6"/><path d="m20 20 4 4"/></svg></div>
<div class="name">DocLens</div><div class="tag">EasyOCR &nbsp; / &nbsp; YandexGPT 5 Lite</div></div>
""")


def heading(number, title):
    st.html(f'<div class="head"><span class="num">0{number}</span>{title}</div>')


left, right = st.columns([1, 1.15], gap="medium")
with left, st.container(key="paper"):
    heading(1, "Оригинал")
    f = st.file_uploader("PDF до 30 страниц или JPG, PNG  ·  до 10 МБ",
                         type=["pdf", "jpg", "jpeg", "png"], on_change=reset)
    if "preview" not in s.pages[0]:
        demo = st.button("Открыть пример с тремя счетами", icon=":material/description:",
                         width="stretch") if not f else False
        if demo or (f and st.button("Распознать документ", type="primary", width="stretch",
                                    icon=":material/document_scanner:")):
            from pathlib import Path
            upload = ("example.pdf", Path(__file__).with_name("example.pdf").read_bytes()) if demo else (f.name, f.getvalue())
            with st.spinner("EasyOCR читает страницы по порядку. Это может занять несколько минут…"):
                pages = post("/ocr?previews=true", files={"file": upload})["pages"]
            reset()
            s.pages = pages
            switch()
            st.rerun()
        st.caption("Текст можно также вставить в редактор. Для демонстрации используйте обезличенные данные.")
    else:
        import base64
        if len(s.pages) > 1:
            st.selectbox("Страница", range(1, len(s.pages)+1), key="page", on_change=switch,
                         format_func=lambda i, total=len(s.pages): f"Страница {i} из {total}", label_visibility="collapsed")
        st.image(base64.b64decode(s.pages[s.page - 1]["preview"]), width="stretch")
        if not f:
            st.button("Закрыть пример", on_click=reset)

with right:
    with st.container(key="notes"):
        heading(2, "Текст документа")
        st.text_area("Текст страницы", key="editor", height=250, on_change=edit,
                     placeholder="Здесь появится распознанный текст. Можно вставить свой…",
                     label_visibility="collapsed")
        if not s.editor.strip() and "preview" in s.pages[0]:
            st.warning("На странице нет текста. Можно добавить его вручную.")
        st.caption(f"Страница {s.page} из {len(s.pages)}   ·   {len(s.editor)} знаков   ·   Правки сохраняются в текущем сеансе")
        multi = len(s.pages) > 1
        if any(p["text"].strip() for p in s.pages):
            st.download_button("Скачать все страницы · TXT" if multi else "Скачать текст · TXT",
                               joined() if multi else s.editor, "document.txt", icon=":material/download:")
    with st.container(key="tools"):
        heading(3, "Анализ с YandexGPT")
        if multi:
            st.radio("Область анализа", ["Эта страница", "Весь документ"], horizontal=True,
                     key="scope", on_change=clear, label_visibility="collapsed")
        text = joined() if multi and s.scope == "Весь документ" else s.editor
        modes = {"Резюме": "summary", "Ключевые факты": "facts", "Исправить ошибки": "correct", "Задать вопрос": "ask"}
        mode = modes[st.selectbox("Задача", list(modes), on_change=clear, label_visibility="collapsed")]
        q = st.text_input("Вопрос", key="question", max_chars=500, on_change=clear) if mode == "ask" else ""
        if len(text) > 12000:
            st.warning("Для анализа выберите одну страницу или фрагмент до 12 000 знаков.")
        if st.button("Анализировать", type="primary", width="stretch", icon=":material/auto_awesome:",
                     disabled=not text.strip() or len(text)>12000 or (mode=="ask" and not q.strip())):
            clear()
            with st.spinner("YandexGPT готовит ответ…"):
                s.result = post("/analyze", json=dict(text=text, task=mode, question=q))
        if "result" in s:
            st.text(s.result["answer"])
            if s.result["truncated"]:
                st.warning("Ответ обрезан. Обработайте текст частями.")
            st.caption("Сверьте ответ с оригиналом, особенно имена, даты и суммы.")
            st.download_button("Скачать результат · TXT", s.result["answer"], "analysis.txt")


