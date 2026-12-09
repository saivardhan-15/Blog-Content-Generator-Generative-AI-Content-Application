import os
import time
import psutil
import streamlit as st
from llama_cpp import Llama

# -----------------------------------------------------------------------------
# 1. Page Configuration
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Bloggenesis | Local AI Blog Studio",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="collapsed"
)

MODEL_PATH = os.path.join("models", "qwen2.5-1.5b-instruct-q4_k_m.gguf")

AUDIENCE_PROFILES = {
    "Researcher": "analytical, precise, and technically detailed",
    "Data Scientist": "practical, technical, and focused on real-world workflows",
    "Common People": "simple, engaging, and easy to understand with everyday examples",
    "Student": "clear, educational, and beginner-friendly"
}

DOMAIN_CONTEXTS = {
    "Artificial Intelligence & Tech": "computer science, artificial intelligence, and modern software technology",
    "General / Auto-Detect": "the most widely recognized modern meaning of the topic",
    "Business & Careers": "industry strategy, workplace productivity, and professional growth",
    "Science & Education": "scientific concepts, academic research, and learning"
}

# -----------------------------------------------------------------------------
# 2. Hardware-Safe Model Loader (Cached in RAM)
# -----------------------------------------------------------------------------
@st.cache_resource(show_spinner="Loading Qwen2.5 1.5B into memory...")
def load_llm():
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(f"Model file not found at: {MODEL_PATH}")

    physical_cores = psutil.cpu_count(logical=False) or 2
    optimal_threads = min(physical_cores, 4)

    return Llama(
        model_path=MODEL_PATH,
        n_ctx=1024,
        n_threads=optimal_threads,
        n_batch=256,
        n_gpu_layers=0,
        verbose=False
    )

# -----------------------------------------------------------------------------
# 3. Output Formatting & Clean Ending Helpers
# -----------------------------------------------------------------------------
def clean_blog_structure(text: str) -> str:
    lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
    if not lines:
        return ""

    title = lines[0].lstrip("#").strip()
    if title.lower().startswith("title:"):
        title = title[6:].strip()

    body_lines = []
    for line in lines[1:]:
        clean_line = line.lstrip("#").strip()
        if len(clean_line.split()) <= 6 and not clean_line.endswith((".", "!", "?", ":")):
            continue
        body_lines.append(clean_line)

    body = "\n\n".join(body_lines)
    return f"# {title}\n\n{body}".strip() if body else f"# {title}"

def ensure_complete_ending(text: str) -> str:
    text = text.strip()
    if not text:
        return text
    if text[-1] in ".!?\"'":
        return text
    last_period = max(text.rfind("."), text.rfind("!"), text.rfind("?"))
    if last_period != -1:
        return text[:last_period + 1]
    return text

# -----------------------------------------------------------------------------
# 4. Terminal & UI Performance Diagnostics
# -----------------------------------------------------------------------------
def evaluate_performance(inference_time: float, word_count: int) -> dict:
    memory_usage_percent = psutil.virtual_memory().percent
    words_per_sec = round(word_count / inference_time, 2) if inference_time > 0 else 0.0

    performance_score = 100 - (inference_time * 0.001 + word_count * 0.1 + memory_usage_percent * 0.5)
    performance_score = round(max(0.0, min(performance_score, 100.0)), 2)

    print("\n" + "*" * 90)
    print("Performance Evaluation Matrix — Qwen2.5 1.5B Instruct")
    print(f"Inference Time     : {round(inference_time, 2)} s ({words_per_sec} words/sec)")
    print(f"Word Count         : {word_count}")
    print(f"Memory Utilization : {memory_usage_percent}%")
    print(f"Performance Score  : {performance_score} / 100")
    print("*" * 90 + "\n")

    return {
        "time": round(inference_time, 2),
        "speed": words_per_sec,
        "words": word_count,
        "ram": memory_usage_percent,
        "score": performance_score
    }

# -----------------------------------------------------------------------------
# 5. Session State & Callbacks
# -----------------------------------------------------------------------------
for key, default in {
    "generating": False,
    "blog_output": "",
    "metrics": None,
    "stopped_early": False
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

def start_generation():
    st.session_state.generating = True
    st.session_state.blog_output = ""
    st.session_state.metrics = None
    st.session_state.stopped_early = False

def stop_generation():
    st.session_state.generating = False
    st.session_state.stopped_early = True

def clear_output():
    st.session_state.blog_output = ""
    st.session_state.metrics = None
    st.session_state.stopped_early = False

# -----------------------------------------------------------------------------
# 6. User Interface
# -----------------------------------------------------------------------------
st.title("🌏 Bloggenesis 🤖")
st.caption("☘️🌿🌏 454 🪴 486 🪴 519 🪴 525 🌏🌿☘️")

input_text = st.text_input(
    "Blog Topic",
    placeholder="e.g., Large Language Models (LLMs) or Retrieval-Augmented Generation"
)

col1, col2, col3 = st.columns([1, 1.3, 1.5])
with col1:
    no_words = st.number_input("Word Count", min_value=100, max_value=450, value=200, step=50)
with col2:
    blog_style = st.selectbox("Target Audience", tuple(AUDIENCE_PROFILES.keys()), index=0)
with col3:
    domain_choice = st.selectbox("Topic Domain", tuple(DOMAIN_CONTEXTS.keys()), index=0)

btn_col1, btn_col2, btn_col3 = st.columns([2, 2, 1])
with btn_col1:
    st.button("✨ Generate Blog", on_click=start_generation, disabled=st.session_state.generating, use_container_width=True)
with btn_col2:
    st.button("🛑 Stop Generation", on_click=stop_generation, disabled=not st.session_state.generating, use_container_width=True)
with btn_col3:
    st.button("🗑️ Clear", on_click=clear_output, disabled=st.session_state.generating or not st.session_state.blog_output, use_container_width=True)

st.divider()
output_box = st.empty()

if st.session_state.blog_output and not st.session_state.generating:
    if st.session_state.stopped_early:
        st.info("Generation stopped safely by user. Partial draft preserved below.")

    output_box.markdown(st.session_state.blog_output)

    if st.session_state.metrics:
        m = st.session_state.metrics
        m_col1, m_col2, m_col3, m_col4 = st.columns(4)
        m_col1.metric("Time", f"{m['time']}s")
        m_col2.metric("Speed", f"{m['speed']} w/s")
        m_col3.metric("Words", m["words"])
        m_col4.metric("RAM Used", f"{m['ram']}%")

    st.download_button(
        label="📥 Download Article (.md)",
        data=st.session_state.blog_output,
        file_name=f"{input_text.strip().replace(' ', '_') or 'blog'}.md",
        mime="text/markdown"
    )

# -----------------------------------------------------------------------------
# 7. Streaming Generation Loop
# -----------------------------------------------------------------------------
if st.session_state.generating:
    if not input_text.strip():
        st.warning("Please enter a blog topic before generating.")
        st.session_state.generating = False
    else:
        try:
            llm = load_llm()
        except FileNotFoundError as err:
            st.error(str(err))
            st.session_state.generating = False
            st.stop()

        topic = input_text.strip()
        tone_instruction = AUDIENCE_PROFILES[blog_style]
        domain_instruction = DOMAIN_CONTEXTS[domain_choice]

        prompt = (
            f"<|im_start|>system\n"
            f"You are a technical writer. Stay strictly on the exact topic given by the user. "
            f"Write in a {tone_instruction} tone for {domain_instruction}. "
            f"Write one '# Title' followed by 3 concise paragraphs directly about the topic. "
            f"Do not output subheadings, bullet lists, or unrelated technologies.<|im_end|>\n"
            f"<|im_start|>user\n"
            f"Topic: {topic}\n"
            f"Target length: ~{no_words} words.<|im_end|>\n"
            f"<|im_start|>assistant\n"
        )

        full_response = ""
        start_time = time.time()
        max_tokens = min(int(no_words * 1.5), 550)

        stream = llm(
            prompt,
            max_tokens=max_tokens,
            temperature=0.3,
            top_p=0.85,
            repeat_penalty=1.08,
            stop=["<|im_end|>", "<|im_start|>", "\n---"],
            stream=True
        )

        for chunk in stream:
            if not st.session_state.generating:
                break
            token_text = chunk["choices"][0]["text"]
            full_response += token_text
            output_box.markdown(clean_blog_structure(full_response) + " ▌")

        inference_time = time.time() - start_time
        formatted_response = clean_blog_structure(full_response)
        cleaned_response = ensure_complete_ending(formatted_response)
        word_count = len(cleaned_response.split())

        st.session_state.blog_output = cleaned_response
        st.session_state.metrics = evaluate_performance(inference_time, word_count)
        st.session_state.generating = False
        st.rerun()