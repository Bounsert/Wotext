import streamlit as st
from collections import Counter
from wordcloud import WordCloud
import matplotlib.pyplot as plt
from textblob import TextBlob
from langdetect import detect
import PyPDF2
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import tempfile
import os

st.set_page_config(page_title="Text Analyzer", page_icon="📝", layout="centered")

st.title("📝 Интеллектуальный Анализатор Текста")

text_input = st.text_area("Введите текст для анализа:", height=200)

uploaded_file = st.file_uploader("Или загрузите файл (TXT или PDF)", type=["txt", "pdf"])

text = ""

if uploaded_file:
    if uploaded_file.type == "text/plain":
        text = uploaded_file.read().decode("utf-8")
    elif uploaded_file.type == "application/pdf":
        pdf_reader = PyPDF2.PdfReader(uploaded_file)
        for page in pdf_reader.pages:
            text += page.extract_text()

if not text and text_input.strip():
    text = text_input

if st.button("🔍 Проанализировать") and text.strip():
    # 1. Определение языка
    try:
        lang = detect(text)
    except:
        lang = "не удалось определить"

    words = [w.lower() for w in text.split() if w.isalpha()]
    counter = Counter(words)
    top_words = counter.most_common(10)

    wc_img_path = None
    if words:
        wc = WordCloud(width=600, height=400, background_color="white").generate(" ".join(words))
        fig, ax = plt.subplots()
        ax.imshow(wc, interpolation="bilinear")
        ax.axis("off")
        st.pyplot(fig)

        tmp_wc = tempfile.NamedTemporaryFile(delete=False, suffix=".png")
        wc.to_file(tmp_wc.name)
        wc_img_path = tmp_wc.name

    sentiment = TextBlob(text).sentiment.polarity
    mood = "😊 Позитивный" if sentiment > 0 else "😐 Нейтральный" if sentiment == 0 else "☹️ Негативный"

    st.markdown(f"**🌍 Язык текста:** `{lang}`")
    st.markdown("**🔑 Топ-10 слов:**")
    for word, count in top_words:
        st.write(f"- {word}: {count}")
    st.markdown(f"**📊 Настроение текста:** {mood}")

    if st.button("💾 Сохранить отчет в PDF"):
        pdf_path = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf").name
        c = canvas.Canvas(pdf_path, pagesize=A4)
        width, height = A4

        c.setFont("Helvetica-Bold", 16)
        c.drawString(50, height - 50, "Отчет по анализу текста")

        c.setFont("Helvetica", 12)
        c.drawString(50, height - 100, f"Язык текста: {lang}")

        c.drawString(50, height - 130, f"Настроение: {mood}")

        c.drawString(50, height - 160, "Топ-10 слов:")
        y = height - 180
        for word, count in top_words:
            c.drawString(70, y, f"{word}: {count}")
            y -= 20

        if wc_img_path:
            c.drawImage(wc_img_path, 50, 200, width=500, height=300)

        c.save()

        with open(pdf_path, "rb") as f:
            st.download_button("⬇️ Скачать PDF", f, file_name="text_report.pdf")

        if wc_img_path and os.path.exists(wc_img_path):
            os.remove(wc_img_path)
        if os.path.exists(pdf_path):
            os.remove(pdf_path)
