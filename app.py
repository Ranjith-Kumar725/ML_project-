import streamlit as st
import requests
import io
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import TableStyle
from reportlab.lib import colors

st.set_page_config(page_title="ADR Risk Predictor", layout="wide")
st.title("🧬 AI Drug Adverse Reaction Risk Predictor")

st.sidebar.header("Patient Information")

age = st.sidebar.slider("Age", 18, 90, 40)

gender_display = st.sidebar.selectbox("Gender", ["Male", "Female"])
gender = 0 if gender_display == "Male" else 1

weight = st.sidebar.number_input("Weight (kg)", 40.0, 120.0, 70.0)
systolic_bp = st.sidebar.slider("Systolic BP", 90, 180, 120)
cholesterol = st.sidebar.slider("Cholesterol", 120, 300, 180)
glucose = st.sidebar.slider("Glucose", 70, 250, 100)
creatinine = st.sidebar.slider("Creatinine", 0.5, 5.0, 1.0)
alt_level = st.sidebar.slider("ALT Level", 5, 200, 40)
num_medications = st.sidebar.slider("Number of Medications", 1, 8, 2)
interaction_score = st.sidebar.slider("Interaction Score", 0, 10, 3)

def generate_pdf(result, risk_category):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer)
    elements = []
    styles = getSampleStyleSheet()

    elements.append(Paragraph("AI Drug Adverse Reaction Report", styles["Title"]))
    elements.append(Spacer(1, 0.5 * inch))

    data = [
        ["Serious ADR Probability", f"{result['serious_risk_probability']*100:.1f}%"],
        ["Risk Category", risk_category],
        ["Liver Risk", result["liver_risk"]],
        ["Kidney Risk", result["kidney_risk"]],
        ["Cardiac Risk", result["cardiac_risk"]],
        ["Allergic Risk", result["allergic_risk"]],
    ]

    table = Table(data, colWidths=[250, 200])
    table.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 1, colors.grey)
    ]))

    elements.append(table)
    doc.build(elements)
    buffer.seek(0)
    return buffer

if st.button("Predict Risk"):

    payload = {
        "age": age,
        "gender": gender,
        "weight": weight,
        "systolic_bp": systolic_bp,
        "cholesterol": cholesterol,
        "glucose": glucose,
        "creatinine": creatinine,
        "alt_level": alt_level,
        "num_medications": num_medications,
        "interaction_score": interaction_score
    }

    response = requests.post("http://127.0.0.1:8000/predict", params=payload)
    result = response.json()

    risk_prob = result["serious_risk_probability"]

    st.metric("Serious ADR Risk Probability",
              f"{risk_prob * 100:.1f}%")

    if risk_prob < 0.30:
        risk_category = "Low"
        st.success("🟢 Low Risk")
    elif risk_prob < 0.70:
        risk_category = "Medium"
        st.warning("🟡 Medium Risk")
    else:
        risk_category = "High"
        st.error("🔴 High Risk")

    st.subheader("Side Effect Predictions")
    st.write("Liver Risk:", result["liver_risk"])
    st.write("Kidney Risk:", result["kidney_risk"])
    st.write("Cardiac Risk:", result["cardiac_risk"])
    st.write("Allergic Risk:", result["allergic_risk"])

    pdf_buffer = generate_pdf(result, risk_category)

    st.download_button(
        label="📄 Download Medical Report (PDF)",
        data=pdf_buffer,
        file_name="ADR_Report.pdf",
        mime="application/pdf"
    )
