# app.py

import streamlit as st
import os
import json
from google import genai
from google.genai import types
from dotenv import load_dotenv

# Load environment variables from .env file (to securely load the API key)
load_dotenv()

# Import the system prompt from prompt.py
from prompt import SYSTEM_PROMPT
# from .prompt import SYSTEM_PROMPT 

# --- Gemini API Configuration ---
# Ensure your GEMINI_API_KEY is set in your environment or a .env file
# The client automatically picks up the key from the environment variable.
try:
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
except Exception as e:
    st.error(f"Error initializing Gemini Client. Make sure your GEMINI_API_KEY is set. Details: {e}")
    st.stop()
    
MODEL_NAME = "gemini-2.5-flash"

def analyze_job_description(jd_text: str):
    """
    Calls the Gemini API to analyze the JD and return structured JSON.
    """
    
    # Configure the model to output a strict JSON response
    config = types.GenerateContentConfig(
        response_mime_type="application/json",
        system_instruction=SYSTEM_PROMPT
    )
    
    # The JD text is the only content part
    contents = [jd_text]

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=contents,
            config=config,
        )
        return response.text
    except Exception as e:
        return json.dumps({"error": f"Gemini API call failed: {e}"})


# --- Streamlit Application Layout ---
st.set_page_config(page_title="Resume Analytics Generator", layout="wide")
st.title("📄 AI Job Description Analytics (Gemini 2.5 Flash)")
st.caption("Paste a Job Description below to get a structured, analytical report.")

# Input area for the Job Description
jd_text = st.text_area(
    "Paste the Full Job Description Here:",
    height=400,
    placeholder="e.g., 'About the job: Key Responsibilities: Works in an agile framework...'"
)

# Button to trigger analysis
if st.button("Generate Analytics Report", use_container_width=True, type="primary"):
    if not jd_text.strip():
        st.error("Please paste a Job Description before running the analysis.")
    else:
        with st.spinner("Analyzing Job Description with Gemini..."):
            json_output = analyze_job_description(jd_text)
            
            # --- Display Results ---
            st.markdown("---")
            st.header("📊 Structured JD Analysis")
            
            try:
                # Attempt to parse the JSON string for pretty display
                data = json.loads(json_output)
                
                # Display the data in a readable Streamlit format (using st.columns)
                
                col1, col2 = st.columns([1, 1])
                col1.subheader("Core Details")
                col1.metric("Role Title", data.get("role_title", "N/A"))
                col1.metric("Experience Level", f"{data['experience'].get('level', 'N/A')} ({data['experience'].get('min_years', 'N/A')} Min)")
                col1.metric("Primary Domain", data.get("domain", "N/A"))

                col2.subheader("JD Quality")
                col2.metric("Quality Score (0-10)", f"{data['jd_quality'].get('score', 'N/A')}")
                col2.info(f"**Comments:** {data['jd_quality'].get('comments', 'N/A')}")

                # Skills, Tech Stack, and Red Flags
                st.subheader("Skills & Technology Breakdown")
                
                col3, col4, col5 = st.columns(3)
                col3.write("**Core Skills (Must-Haves)**")
                col3.markdown("\n".join([f"* **{s}**" for s in data["skills"]["core_skills"]]))

                col4.write("**Secondary Skills & Tools**")
                col4.markdown(
                    "\n".join([f"* {s}" for s in data["skills"]["secondary_skills"]]) + 
                    "\n---\n" + 
                    "\n".join([f"* {t} (Dev/Tool)" for t in data["tools"]["dev_tools"]])
                )

                col5.write("**Tech Stack & Red Flags**")
                col5.markdown(
                    "\n".join([f"* **{lang}** (Lang)" for lang in data["tech_stack"]["languages"]]) + 
                    "\n" + 
                    "\n".join([f"* {framework} (Framework)" for framework in data["tech_stack"]["frameworks"]])
                )
                
                st.markdown("---")
                
                st.subheader("🔥 Red Flags & Keyword Priority")
                col6, col7 = st.columns(2)
                col6.write("**🚨 Red Flags**")
                col6.markdown("\n".join([f"* *{r}*" for r in data["red_flags"]]))
                
                col7.write("**⭐ Top Keyword Priority**")
                # Sort keywords by score for display
                keywords = data["keyword_priority"]
                sorted_keywords = sorted(keywords.items(), key=lambda item: item[1], reverse=True)
                col7.markdown("\n".join([f"* **{k}** (Score: {v:.2f})" for k, v in sorted_keywords]))

                st.markdown("---")
                st.subheader("💻 Raw JSON Output (For Integration)")
                st.json(data)
                
            except json.JSONDecodeError:
                st.error("Failed to parse the response as valid JSON.")
                st.code(json_output, language="json")
            except KeyError as e:
                st.error(f"Missing expected key in JSON structure: {e}. Check the model's output for errors.")
                st.code(json_output, language="json")

# --- Footer/Instructions ---
st.sidebar.markdown("## Setup Instructions")
st.sidebar.markdown(
    """
1.  **Install Libraries:** `pip install streamlit google-genai python-dotenv`
2.  **Get API Key:** Get your **`GEMINI_API_KEY`** from Google AI Studio.
3.  **Create `.env` File:** Create a file named `.env` in your project folder:
    ```
    GEMINI_API_KEY="YOUR_API_KEY_HERE"
    ```
4.  **Save Files:** Save the code above as `app.py` and the prompt as `prompt.py`.
5.  **Run:** `streamlit run app.py`
"""
)