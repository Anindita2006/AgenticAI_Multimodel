"""
Streamlit front-end: page layout with title, caption, question input,
and model multiselect.  No API calls yet.
"""

import streamlit as st
from main import ask, MODELS, PRICES

# Page config
st.set_page_config(page_title="Multi-Model Comparison Tool", layout="wide")

st.title("Multi-Model Comparison Tool")
st.caption(
    "Ask one question to several LLMs via OpenRouter and compare "
    "their answers, latency, token usage, and cost."
)
st.caption(
    "*Prices shown are illustrative — actual costs depend on OpenRouter's current rates.*"
)

# Question input
question = st.text_area(
    "Your question",
    value="What is the capital of France?",
    height=100,
)

# Model selection
selected_models = st.multiselect(
    "Select models to compare",
    options=MODELS,
    default=MODELS,
)

# Track whether a run is in progress to disable the button
if "running" not in st.session_state:
    st.session_state.running = False

# Run comparison
button_clicked = st.button(
    "Compare models",
    type="primary",
    disabled=st.session_state.running,
)

if button_clicked:
    if not question.strip():
        st.warning("Please enter a question before comparing models.")
    elif not selected_models:
        st.warning("Please select at least one model.")
    else:
        st.session_state.running = True
        st.rerun()

if st.session_state.running:
    results = []
    with st.spinner("Querying models..."):
        for model in selected_models:
            try:
                res = ask(question, model)
                results.append((model, res, None))
            except Exception as e:
                results.append((model, None, str(e)))

    st.session_state.running = False

    # Display results in side-by-side columns
    st.divider()

    # Subtle alternating background colours for result cards
    st.markdown(
        """
        <style>
        .result-card {
            padding: 1rem 1.25rem;
            border-radius: 8px;
            background: #f4f6f8;
        }
        .result-card:nth-child(2) {
            background: #eef2f5;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    cols = st.columns(len(results))
    for i, (model, res, err) in enumerate(results):
        with cols[i]:
            st.markdown(f'<div class="result-card">', unsafe_allow_html=True)
            st.subheader(model)
            if err:
                st.error(f"Error: {err}")
            else:
                st.write(res["answer"])
                col_a, col_b = st.columns(2)
                col_a.metric("Latency", f"{res['latency_s']}s")
                col_b.metric("Cost", f"${res['cost_usd']}")
            st.markdown("</div>", unsafe_allow_html=True)
