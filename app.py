import streamlit as st
import pandas as pd
import json
from groq import Groq

# ==========================================
# SYSTEM CONFIGURATION
# ==========================================
# Use a fresh key if your previous one was flagged.
GROQ_API_KEY = st.secrets["GROQ_API_KEY"]

# ==========================================
# ENGINE CORE (GROQ-POWERED)
# ==========================================

def execute_diagnostic_pipeline(api_key, source_code):
    try:
        client = Groq(api_key=api_key)
        
        prompt = f"""
        Act as a compiler diagnostic engine. Perform Lexical DFA and Syntactical PDA analysis.
        Return ONLY a JSON object with these EXACT keys:
        {{
            "lex_errors_count": int,
            "syn_errors_count": int,
            "total_astar_cost": int,
            "lexical_data": [{{"Line": int, "Lexeme": str, "Token Type": str, "Status": str, "Action": str}}],
            "syntax_data": [{{"Line": any, "State": str, "Token": str, "Stack": str, "A* Action": str}}],
            "corrected_code": "Full source code with all errors fixed",
            "engine_report": "Technical summary"
        }}
        Code to analyze:
        {source_code}
        """
        
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": "You are a compiler backend. Output only valid JSON. Ensure the 'corrected_code' is properly formatted."},
                {"role": "user", "content": prompt}
            ],
            model="llama-3.3-70b-versatile",
            response_format={"type": "json_object"}
        )
        
        return json.loads(chat_completion.choices[0].message.content), None
    except Exception as e:
        return None, f"Groq Error: {str(e)}"

# ==========================================
# ADAPTIVE UI THEMING
# ==========================================

st.set_page_config(page_title="Automata Diagnostic Portal", layout="wide")

# This CSS uses "var(--...)" which tells Streamlit to use its own theme colors
# for the background and text, ensuring visibility in BOTH modes.
st.markdown("""
    <style>
    /* Main background and text adapt to Streamlit's theme */
    .stApp {
        background-color: var(--background-color);
        color: var(--text-color);
    }
    
    /* Header styling with a semi-transparent accent */
    .top-banner {
        background-color: #7D4CDB; 
        color: white; 
        padding: 1.5rem; 
        border-radius: 12px; 
        margin-bottom: 2rem;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }

    /* Fix for text area visibility */
    .stTextArea textarea {
        background-color: var(--secondary-background-color);
        color: var(--text-color);
        border: 1px solid var(--secondary-background-color);
        font-family: 'Courier New', monospace;
    }

    /* Metric and Tab label visibility fixes */
    [data-testid="stMetricValue"] {
        color: #7D4CDB !important;
    }
    
    .stTabs [data-baseweb="tab-list"] button {
        color: var(--text-color);
    }
    </style>
""", unsafe_allow_html=True)

def main():
    st.markdown('<div class="top-banner"><h1>Automata Diagnostic Portal</h1><p>High-Speed Traversal Engine | Responsive Mode</p></div>', unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1.3], gap="large")

    if 'code_input' not in st.session_state:
        st.session_state.code_input = '#include <stdio.h>\n\nint main() {\n    prntf("Hello World");\n    retun 0;\n}'

    with col1:
        st.subheader("Source Workspace")
        with st.form("code_form"):
            source_code = st.text_area("Input", value=st.session_state.code_input, height=450, label_visibility="collapsed")
            analyze_btn = st.form_submit_button("Run Diagnostic ⚡")

    with col2:
        st.subheader("Diagnostic Telemetry")
        if not analyze_btn:
            st.info("System Ready. Enter code to begin.")
        else:
            st.session_state.code_input = source_code
            with st.spinner("Analyzing via Groq LPU..."):
                data, error = execute_diagnostic_pipeline(GROQ_API_KEY, source_code)
                
            if error:
                st.error(error)
            else:
                tabs = st.tabs(["📊 Stats", "🔍 DFA", "⛓️ PDA", "✅ Corrected", "📝 Report"])
                
                with tabs[0]:
                    m1, m2, m3 = st.columns(3)
                    m1.metric("Lexical", data["lex_errors_count"])
                    m2.metric("Syntax", data["syn_errors_count"])
                    m3.metric("A* Cost", data["total_astar_cost"])
                
                with tabs[1]:
                    st.dataframe(pd.DataFrame(data["lexical_data"]), use_container_width=True, hide_index=True)
                
                with tabs[2]:
                    st.dataframe(pd.DataFrame(data["syntax_data"]), use_container_width=True, hide_index=True)
                
                with tabs[3]:
                    st.code(data["corrected_code"], language="cpp")
                
                with tabs[4]:
                    st.markdown(data['engine_report'])

if __name__ == "__main__":
    main()