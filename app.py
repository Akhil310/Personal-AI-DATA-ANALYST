import streamlit as st
import pandas as pd
import re

from analyst import run_code
from llm_engine import ask_llm

from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

st.set_page_config(page_title="AI Data Analyst", layout="wide")

st.title("🧠 AI Data Analyst (Final Version)")

# ---------------- FILE UPLOAD ----------------
uploaded = st.file_uploader("Upload dataset", type=["csv","xlsx","json"])

if uploaded is None:
    st.info("Upload dataset to start")
    st.stop()

# ---------------- LOAD DATA ----------------
try:
    if uploaded.name.endswith(".csv"):
        df = pd.read_csv(uploaded)
    elif uploaded.name.endswith(".xlsx"):
        df = pd.read_excel(uploaded)
    elif uploaded.name.endswith(".json"):
        df = pd.read_json(uploaded)
    else:
        st.error("Unsupported file")
        st.stop()
except Exception as e:
    st.error(f"Error loading file: {e}")
    st.stop()

st.success("Dataset Loaded")

# ---------------- PREVIEW ----------------
st.subheader("📊 Dataset Preview")
st.dataframe(df.head())

# ---------------- SUMMARY ----------------
st.subheader("📈 Dataset Summary")
st.write("Rows:", df.shape[0])
st.write("Columns:", df.shape[1])
st.write("Columns:", list(df.columns))

# ---------------- USER INPUT ----------------
question = st.text_input("💬 Ask your question")

# ---------------- ANALYSIS ----------------
if st.button("Analyze"):

    with st.spinner("🤖 AI analyzing..."):

        # 🔥 HEATMAP FIX
        if "heatmap" in question.lower() or "correlation" in question.lower():

            numeric_df = df.select_dtypes(include=['number'])

            if numeric_df.shape[1] >= 2:
                code = """
plt.figure(figsize=(8,6))
corr = df.select_dtypes(include=['number']).corr()
sns.heatmap(corr, annot=True, cmap='coolwarm')
"""
            else:
                st.error("Not enough numeric columns")
                st.stop()

        # 🔥 SCATTER FIX
        elif "scatter" in question.lower():

            cols = df.select_dtypes(include=['number']).columns

            if len(cols) >= 2:
                x = cols[0]
                y = cols[1]

                code = f"""
plt.figure()
plt.scatter(df['{x}'], df['{y}'])
plt.xlabel('{x}')
plt.ylabel('{y}')
plt.title('{x} vs {y}')
"""
            else:
                st.error("Need at least 2 numeric columns")
                st.stop()

        else:
            prompt = f"""
You are an expert data analyst.

Dataset columns:
{list(df.columns)}

Write ONLY Python code.

Rules:
- DataFrame is df
- Do NOT redefine df
- Do NOT import libraries
- Use correct column names
- Always define variables before using
- Use plt.figure() before plots
- No explanation
"""

            response = ask_llm(prompt + "\nUser Question:\n" + question)

            match = re.search(r"```python(.*?)```", response, re.DOTALL)
            code = match.group(1) if match else response

            # 🔥 SMART CLEANING
            code = code.replace("```", "").strip()

            filtered_lines = []

            for line in code.split("\n"):
                line = line.strip()

                if line == "":
                    continue

                if any(word in line.lower() for word in ["here is", "example", "this code"]):
                    continue

                filtered_lines.append(line)

            code = "\n".join(filtered_lines)

        # Ensure plot exists
        if "plt.figure" not in code:
            code = "plt.figure()\n" + code

        st.subheader("🧾 Generated Code")
        st.code(code)

        result = run_code(df, code)

        if result["type"] == "image":
            st.subheader("📈 Visualization")
            st.image(result["data"], use_container_width=True)

        elif result["type"] == "dataframe":
            st.dataframe(result["data"])

        else:
            st.write(result["data"])

# ---------------- INSIGHTS ----------------
if st.button("Generate AI Insights"):

    with st.spinner("🤖 Generating insights..."):

        prompt = f"""
Dataset columns:
{list(df.columns)}

Give 5 short bullet insights.
"""

        insights = ask_llm(prompt)

        if "⚠️" in insights:
            st.error(insights)
        else:
            st.subheader("📊 Insights")
            st.write(insights)

            # PDF
            def generate_pdf(text):
                file_path = "report.pdf"
                doc = SimpleDocTemplate(file_path)
                styles = getSampleStyleSheet()

                content = []
                content.append(Paragraph("AI Report", styles['Title']))
                content.append(Spacer(1, 12))
                content.append(Paragraph(text, styles['Normal']))

                doc.build(content)
                return file_path

            pdf = generate_pdf(insights)

            with open(pdf, "rb") as f:
                st.download_button("📥 Download Report", f, file_name="report.pdf")