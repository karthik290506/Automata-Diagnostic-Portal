import streamlit as st
import pandas as pd
import json
from groq import Groq

# ==========================================
# SYSTEM CONFIGURATION
# ==========================================
# Use st.secrets for deployment, or paste your key for local testing
try:
    GROQ_API_KEY = st.secrets["GROQ_API_KEY"]
except:
    GROQ_API_KEY = "PASTE_YOUR_GROQ_KEY_HERE"

# ==========================================
# ENGINE CORE
# ==========================================

def execute_diagnostic_pipeline(api_key, source_code, lev_dist, astar_depth):
    try:
        client = Groq(api_key=api_key)
        
        prompt = f"""
        Act as a compiler diagnostic engine. Perform Lexical DFA and Syntactical PDA analysis.
        Use a Max Levenshtein Distance of {lev_dist} for lexical recovery.
        Use an A* Search Depth of {astar_depth} for syntax error recovery.

        Return ONLY a JSON object with:
        {{
            "lex_errors_count": int,
            "syn_errors_count": int,
            "total_astar_cost": int,
            "lexical_data": [{{"Line": int, "Lexeme": str, "Token Type": str, "Status": str, "Action": str}}],
            "syntax_data": [{{"Line": any, "State": str, "Token": str, "Stack": str, "A* Action": str}}],
            "corrected_code": "Full source code fixed",
            "engine_report": "Technical summary"
        }}
        Code: {source_code}
        """
        
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": "You are a compiler backend. Output only valid JSON."},
                {"role": "user", "content": prompt}
            ],
            model="llama-3.3-70b-versatile",
            response_format={"type": "json_object"}
        )
        return json.loads(chat_completion.choices[0].message.content), None
    except Exception as e:
        return None, f"Kernel Error: {str(e)}"

# ==========================================
# UI & ADAPTIVE THEMING
# ==========================================

st.set_page_config(page_title="Smart Error Compiler", layout="wide")

# Sidebar with your custom sliders
with st.sidebar:
    st.header("⚙️ Engine Heuristics")
    
    # Matching the sliders from your image
    lev_dist = st.slider("Max Levenshtein Distance (Lexical)", 0, 5, 2)
    astar_depth = st.slider("A* Search Depth Heuristic", 10, 200, 50)
    
    st.markdown("---")
    st.info("Engine: Groq Llama-3.3\nHeuristics: Active")

st.markdown("""
    <style>
    .stApp { background-color: var(--background-color); color: var(--text-color); }
    .top-banner {
        background-color: #7D4CDB; color: white; padding: 1.5rem; 
        border-radius: 12px; margin-bottom: 2rem;
    }
    .stTextArea textarea { font-family: 'Courier New', monospace; }
    [data-testid="stMetricValue"] { color: #7D4CDB !important; }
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
            st.info("System Ready. Adjust sliders in the sidebar and click Run.")
        else:
            with st.spinner("Analyzing via Groq LPU..."):
                data, error = execute_diagnostic_pipeline(GROQ_API_KEY, source_code, lev_dist, astar_depth)
                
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