import streamlit as st
import pandas as pd
import re
import os

# --- Page Configuration ---
st.set_page_config(
    page_title="AI Resume - JD Matcher",
    page_icon="💼",
    layout="wide"
)

# --- Helper Text Cleaning Function (From your Draft) ---
def clean_text(text):
    if not text:
        return ""
    text = str(text).lower()
    text = re.sub(r'[\r\n\t]+', ' ', text)  # Remove newlines & tabs
    text = re.sub(r'[^\w\s\.\,\-\@\:\/]', '', text)  # Drop special characters
    text = re.sub(r'\s+', ' ', text).strip()  # Normalize whitespace
    return text

# --- Mock Inference Engine ---
# Replace this function later with your trained model inference logic
def calculate_match(resume, jd):
    cleaned_resume = clean_text(resume)
    cleaned_jd = clean_text(jd)
    
    if not cleaned_resume or not cleaned_jd:
        return 0.0, []
        
    # Temporary rules-based mockup until your transformer/tfidf models are saved
    resume_words = set(cleaned_resume.split())
    jd_words = set(cleaned_jd.split())
    
    overlap = resume_words.intersection(jd_words)
    important_keywords = [w for w in overlap if len(w) > 4][:5] # Grab up to 5 matching words
    
    # Generate a dummy matching score based on word intersection
    score = min(len(overlap) / max(len(jd_words), 1) * 3.5, 1.0)
    return score, important_keywords

# --- UI Setup ---
st.title("💼 AI Resume & Job Description Matching Tool")
st.markdown("Upload a resume and paste a job description to check candidate compatibility score.")

# Layout: Two columns for input fields
col1, col2 = st.columns(2)

with col1:
    st.subheader("1. Candidate Resume")
    resume_input_type = st.radio("Choose input method for Resume:", ("Paste Text", "Upload File"))
    
    resume_text = ""
    if resume_input_type == "Paste Text":
        resume_text = st.text_area("Paste Resume Text Here:", height=300, placeholder="John Doe... Experienced Python Engineer...")
    else:
        uploaded_file = st.file_uploader("Choose a text file", type=["txt"])
        if uploaded_file is not None:
            resume_text = str(uploaded_file.read(), "utf-8")
            st.success("Resume loaded successfully!")

with col2:
    st.subheader("2. Job Description (JD)")
    st.markdown("<br>", unsafe_allow_html=True) # FIXED: Changed from unsafe_allow_index
    jd_text = st.text_area("Paste Job Description Here:", height=300, placeholder="We are looking for a Python Engineer skilled in machine learning...")

# --- Trigger Action ---
st.markdown("---")
if st.button("Analyze Match", type="primary", use_container_width=True):
    if not resume_text.strip():
        st.error("Please provide a Resume before running the analysis.")
    elif not jd_text.strip():
        st.error("Please provide a Job Description before running the analysis.")
    else:
        with st.spinner("Processing text and calculating compatibility..."):
            
            # Run model matching score calculation
            match_percentage, key_skills = calculate_match(resume_text, jd_text)
            
            # --- Results Display Layout ---
            st.success("Analysis Complete!")
            
            res_col1, res_col2 = st.columns(2)
            
            with res_col1:
                st.metric(label="Overall Match Score", value=f"{match_percentage * 100:.1f}%")
                
                # Simple color-coded visual status card
                if match_percentage >= 0.75:
                    st.info("🔥 **Strong Fit**: This candidate highly aligns with your core requirements.")
                elif match_percentage >= 0.45:
                    st.warning("⚠️ **Moderate Fit**: Candidate lacks some specific keywords or secondary skills.")
                else:
                    st.error("❌ **Low Fit**: Significant skill mismatch identified.")
            
            with res_col2:
                st.subheader("Key Overlapping Concepts")
                if key_skills:
                    # Render matching keywords as tag blocks
                    st.write("Identified mutual background domains:")
                    tags_html = "".join([f"<span style='background-color:#0e1117; padding:5px 10px; margin:5px; border-radius:5px; border:1px solid #4d4d4d; display:inline-block;'>{skill}</span>" for skill in key_skills])
                    st.markdown(tags_html, unsafe_allow_html=True)
                else:
                    st.write("No strong contextual matching keywords found between both profiles.")
