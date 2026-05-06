import html
import time

import streamlit as st
from openai import RateLimitError

from agents import build_reader_agent, build_search_agent, critic_chain, writer_chain


st.set_page_config(
    page_title="ResearchMind | AI Research Console",
    page_icon="RM",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=DM+Mono:wght@300;400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    color: #eef2f7;
}

.stApp {
    background:
        radial-gradient(circle at 18% -10%, rgba(255, 142, 69, 0.16), transparent 34%),
        radial-gradient(circle at 90% 8%, rgba(47, 130, 206, 0.14), transparent 30%),
        radial-gradient(circle at 80% 105%, rgba(63, 200, 150, 0.10), transparent 28%),
        linear-gradient(180deg, #070a10 0%, #101218 52%, #0a0d12 100%);
}

#MainMenu, footer, header { visibility: hidden; }
.block-container { max-width: 1280px; padding: 0.75rem 1.75rem 2.5rem; }

.topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
    padding: 0.55rem 0 0.8rem;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    margin-bottom: 1rem;
}

.brand-lockup {
    display: flex;
    align-items: center;
    gap: 0.75rem;
}

.brand-mark {
    width: 36px;
    height: 36px;
    border-radius: 10px;
    display: grid;
    place-items: center;
    color: #071015;
    font-size: 0.78rem;
    font-weight: 900;
    background: linear-gradient(135deg, #ffb260 0%, #ff6a22 58%, #3ad0a2 100%);
    box-shadow: 0 12px 34px rgba(255, 112, 36, 0.22);
}

.brand-name {
    font-size: 0.98rem;
    font-weight: 800;
    color: #f7f9fc;
}

.brand-sub {
    font-family: 'DM Mono', monospace;
    color: #737d8a;
    font-size: 0.66rem;
    letter-spacing: 0.13em;
    text-transform: uppercase;
    margin-top: 0.08rem;
}

.topbar-right {
    display: flex;
    align-items: center;
    gap: 0.7rem;
    color: #9ca5b2;
    font-size: 0.78rem;
}

.status-pill {
    border: 1px solid rgba(73, 204, 151, 0.24);
    background: rgba(73, 204, 151, 0.08);
    color: #62e3b1;
    border-radius: 999px;
    padding: 0.34rem 0.72rem;
    font-family: 'DM Mono', monospace;
    font-size: 0.68rem;
    letter-spacing: 0.08em;
}

.page-intro {
    display: grid;
    grid-template-columns: minmax(0, 1.2fr) minmax(320px, 0.8fr);
    justify-content: space-between;
    align-items: center;
    gap: 1.5rem;
    margin-bottom: 0.85rem;
    padding: 1.15rem 1.25rem;
    border: 1px solid rgba(255, 255, 255, 0.075);
    border-radius: 14px;
    background:
        linear-gradient(135deg, rgba(255, 143, 61, 0.075), rgba(255, 255, 255, 0.025) 45%, rgba(63, 200, 150, 0.045));
}

.intro-eyebrow {
    font-family: 'DM Mono', monospace;
    font-size: 0.68rem;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: #ffad66;
    margin-bottom: 0.35rem;
}

.page-title {
    margin: 0;
    color: #f8fafc;
    font-size: clamp(1.85rem, 3.4vw, 3.35rem);
    font-weight: 800;
    line-height: 1.02;
}

.page-title span { color: #ff8f3d; }

.intro-copy {
    color: #9aa4b2;
    max-width: 500px;
    font-size: 0.9rem;
    line-height: 1.55;
    margin-bottom: 0.25rem;
}

.metric-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 0.7rem;
    margin: 0.85rem 0 1.1rem;
}

.metric-card {
    min-height: 70px;
    background: linear-gradient(180deg, rgba(255, 255, 255, 0.055), rgba(255, 255, 255, 0.026));
    border: 1px solid rgba(255, 255, 255, 0.085);
    border-radius: 10px;
    padding: 0.78rem 0.9rem;
}

.metric-label {
    font-family: 'DM Mono', monospace;
    font-size: 0.65rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #727b86;
    margin-bottom: 0.32rem;
}

.metric-value {
    color: #f3f6fa;
    font-size: 1.05rem;
    font-weight: 800;
}

.metric-note {
    color: #818a96;
    font-size: 0.75rem;
    margin-top: 0.18rem;
}

.workspace-card {
    background: linear-gradient(180deg, rgba(255, 255, 255, 0.052), rgba(255, 255, 255, 0.028));
    border: 1px solid rgba(255, 255, 255, 0.085);
    border-radius: 11px;
    padding: 1rem;
    box-shadow: 0 24px 70px rgba(0, 0, 0, 0.18);
}

.input-title {
    font-size: 0.98rem;
    font-weight: 800;
    color: #f3f6fa;
    margin-bottom: 0.36rem;
}

.input-copy {
    color: #8d97a5;
    font-size: 0.86rem;
    line-height: 1.52;
    margin-bottom: 0.25rem;
}

.workspace-note {
    color: #78818d;
    font-size: 0.8rem;
    line-height: 1.55;
    margin-top: 0.85rem;
}

.stTextInput > label {
    font-family: 'DM Mono', monospace !important;
    font-size: 0.7rem !important;
    letter-spacing: 0.16em !important;
    text-transform: uppercase !important;
    color: #ffad66 !important;
    font-weight: 500 !important;
}

.stTextInput > div > div > input {
    background: rgba(9, 13, 19, 0.72) !important;
    border: 1px solid rgba(255, 255, 255, 0.11) !important;
    border-radius: 9px !important;
    color: #f4f7fb !important;
    font-size: 1rem !important;
    padding: 0.82rem 1rem !important;
}

.stTextInput > div > div > input:focus {
    border-color: #ff8f3d !important;
    box-shadow: 0 0 0 3px rgba(255, 143, 61, 0.13) !important;
}

.stButton > button {
    background: linear-gradient(135deg, #ffb260 0%, #ff6a22 100%) !important;
    color: #081015 !important;
    font-weight: 800 !important;
    font-size: 0.96rem !important;
    border: 0 !important;
    border-radius: 9px !important;
    padding: 0.78rem 1.4rem !important;
    box-shadow: 0 12px 34px rgba(255, 115, 36, 0.22) !important;
    transition: transform 0.15s ease, box-shadow 0.15s ease !important;
}

.stButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 18px 42px rgba(255, 115, 36, 0.32) !important;
}

.section-heading {
    font-size: 0.98rem;
    font-weight: 800;
    color: #f3f6fa;
    margin: 0 0 0.75rem;
}

.step-card {
    background: linear-gradient(180deg, rgba(255, 255, 255, 0.05), rgba(255, 255, 255, 0.025));
    border: 1px solid rgba(255, 255, 255, 0.085);
    border-radius: 10px;
    padding: 0.82rem 0.9rem 0.82rem 1.05rem;
    margin-bottom: 0.58rem;
    position: relative;
    overflow: hidden;
}

.step-card::before {
    content: '';
    position: absolute;
    left: 0;
    top: 0;
    bottom: 0;
    width: 3px;
    background: rgba(255, 255, 255, 0.08);
}

.step-card.active {
    border-color: rgba(255, 154, 74, 0.48);
    background: rgba(255, 154, 74, 0.07);
}

.step-card.active::before { background: #ff9b4a; }

.step-card.done {
    border-color: rgba(80, 200, 120, 0.32);
    background: rgba(80, 200, 120, 0.045);
}

.step-card.done::before { background: #50c878; }

.step-header {
    display: flex;
    align-items: center;
    gap: 0.75rem;
}

.step-num {
    font-family: 'DM Mono', monospace;
    font-size: 0.68rem;
    letter-spacing: 0.14em;
    color: #ffad66;
}

.step-title {
    font-size: 0.9rem;
    font-weight: 750;
    color: #f3f6fa;
}

.step-status {
    margin-left: auto;
    font-family: 'DM Mono', monospace;
    font-size: 0.67rem;
    letter-spacing: 0.1em;
}

.status-waiting { color: #68717d; }
.status-running { color: #ffad66; }
.status-done { color: #50c878; }

.step-desc {
    font-size: 0.78rem;
    color: #8c95a1;
    margin-top: 0.32rem;
}

.chip-row {
    display: flex;
    gap: 0.5rem;
    flex-wrap: wrap;
    margin-top: 0.85rem;
}

.chip-label {
    font-family: 'DM Mono', monospace;
    font-size: 0.67rem;
    color: #717a86;
    letter-spacing: 0.1em;
    padding-top: 0.28rem;
}

.chip {
    background: rgba(255, 255, 255, 0.045);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 7px;
    padding: 0.28rem 0.7rem;
    color: #9ca5b2;
    font-size: 0.76rem;
}

.divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.12), transparent);
    margin: 1rem 0 1.15rem;
}

.workbench-title {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
    margin: 0.2rem 0 0.85rem;
}

.workbench-title h2 {
    color: #f3f6fa;
    font-size: 1.02rem;
    line-height: 1.2;
    margin: 0;
}

.workbench-title span {
    font-family: 'DM Mono', monospace;
    font-size: 0.66rem;
    letter-spacing: 0.12em;
    color: #727b86;
    text-transform: uppercase;
}

.result-card {
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 12px;
    padding: 1.35rem 1.5rem;
    margin: 1rem 0 1.1rem;
}

.result-card.report { border-color: rgba(255, 143, 61, 0.24); }
.result-card.feedback { border-color: rgba(80, 200, 120, 0.24); }

.panel-label {
    font-family: 'DM Mono', monospace;
    font-size: 0.7rem;
    font-weight: 500;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    padding-bottom: 0.7rem;
    margin-bottom: 1.05rem;
}

.panel-label.orange {
    color: #ffad66;
    border-bottom: 1px solid rgba(255, 143, 61, 0.16);
}

.panel-label.green {
    color: #50c878;
    border-bottom: 1px solid rgba(80, 200, 120, 0.16);
}

.raw-content {
    color: #cdd5de;
    font-size: 0.9rem;
    line-height: 1.7;
    white-space: pre-wrap;
}

details {
    background: rgba(255, 255, 255, 0.025) !important;
    border-radius: 10px !important;
    border: 1px solid rgba(255, 255, 255, 0.06) !important;
}

details summary {
    font-family: 'DM Mono', monospace !important;
    font-size: 0.75rem !important;
    color: #a5aeb9 !important;
    letter-spacing: 0.08em !important;
}

.notice {
    font-family: 'DM Mono', monospace;
    font-size: 0.72rem;
    color: #68717d;
    text-align: center;
    margin-top: 2.5rem;
    letter-spacing: 0.08em;
}

.stAlert { background: rgba(255, 255, 255, 0.04) !important; }

@media (max-width: 900px) {
    .page-intro { display: block; }
    .metric-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
</style>
""",
    unsafe_allow_html=True,
)


def init_state() -> None:
    defaults = {
        "results": {},
        "running": False,
        "done": False,
        "current_step": None,
        "error": None,
        "last_topic": "",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def step_state(step: str) -> str:
    if step in st.session_state.results:
        return "done"
    if st.session_state.running and st.session_state.current_step == step:
        return "running"
    return "waiting"


def step_card(num: str, title: str, state: str, desc: str) -> None:
    labels = {
        "waiting": ("WAITING", "status-waiting"),
        "running": ("RUNNING", "status-running"),
        "done": ("DONE", "status-done"),
    }
    label, status_class = labels[state]
    card_class = {"running": "active", "done": "done"}.get(state, "")

    st.markdown(
        f"""
<div class="step-card {card_class}">
    <div class="step-header">
        <span class="step-num">{num}</span>
        <span class="step-title">{title}</span>
        <span class="step-status {status_class}">{label}</span>
    </div>
    <div class="step-desc">{desc}</div>
</div>
""",
        unsafe_allow_html=True,
    )


def metric_card(label: str, value: str, note: str) -> None:
    st.markdown(
        f"""
<div class="metric-card">
    <div class="metric-label">{label}</div>
    <div class="metric-value">{value}</div>
    <div class="metric-note">{note}</div>
</div>
""",
        unsafe_allow_html=True,
    )


def raw_panel(label: str, content: str) -> None:
    safe_content = html.escape(content or "No content returned.")
    st.markdown(
        f"""
<div class="result-card">
    <div class="panel-label orange">{label}</div>
    <div class="raw-content">{safe_content}</div>
</div>
""",
        unsafe_allow_html=True,
    )


def run_pipeline_steps(topic: str) -> None:
    results = {}

    st.session_state.current_step = "search"
    search_agent = build_search_agent()
    with st.spinner("Search Agent is gathering recent web information..."):
        search_result = search_agent.invoke(
            {"messages": [("user", f"Find recent, reliable and detailed information about: {topic}")]}
        )
    results["search"] = search_result["messages"][-1].content
    st.session_state.results = dict(results)

    st.session_state.current_step = "reader"
    reader_agent = build_reader_agent()
    with st.spinner("Reader Agent is scraping the most relevant source..."):
        reader_result = reader_agent.invoke(
            {
                "messages": [
                    (
                        "user",
                        f"Based on the following search results about '{topic}', "
                        "pick the most relevant URL and scrape it for deeper content.\n\n"
                        f"Search Results:\n{results['search'][:800]}",
                    )
                ]
            }
        )
    results["reader"] = reader_result["messages"][-1].content
    st.session_state.results = dict(results)

    st.session_state.current_step = "writer"
    research_combined = (
        f"SEARCH RESULTS:\n{results['search']}\n\n"
        f"DETAILED SCRAPED CONTENT:\n{results['reader']}"
    )
    with st.spinner("Writer Chain is drafting the research report..."):
        results["writer"] = writer_chain.invoke({"topic": topic, "research": research_combined})
    st.session_state.results = dict(results)

    st.session_state.current_step = "critic"
    with st.spinner("Critic Chain is reviewing the report..."):
        results["critic"] = critic_chain.invoke({"report": results["writer"]})
    st.session_state.results = dict(results)

    st.session_state.current_step = None
    st.session_state.running = False
    st.session_state.done = True


init_state()

completed_steps = len(st.session_state.results)
run_state = "READY" if not st.session_state.running else "RUNNING"
report_state = "AVAILABLE" if "writer" in st.session_state.results else "PENDING"
feedback_state = "AVAILABLE" if "critic" in st.session_state.results else "PENDING"

st.markdown(
    f"""
<div class="topbar">
    <div class="brand-lockup">
        <div class="brand-mark">RM</div>
        <div>
            <div class="brand-name">ResearchMind</div>
            <div class="brand-sub">Multi-agent research console</div>
        </div>
    </div>
    <div class="topbar-right">
        <span>LangChain pipeline</span>
        <span class="status-pill">{run_state}</span>
    </div>
</div>
<div class="page-intro">
    <div>
        <div class="intro-eyebrow">Workspace</div>
        <h1 class="page-title">Research command <span>center</span></h1>
    </div>
    <div class="intro-copy">
        Run a four-stage research workflow that searches the web, extracts source material,
        drafts a report, and reviews the result in one focused interface.
    </div>
</div>
""",
    unsafe_allow_html=True,
)

st.markdown('<div class="metric-grid">', unsafe_allow_html=True)
metric_cols = st.columns(4)
with metric_cols[0]:
    metric_card("Agents", "4", "Search, reader, writer, critic")
with metric_cols[1]:
    metric_card("Progress", f"{completed_steps}/4", "Completed pipeline stages")
with metric_cols[2]:
    metric_card("Report", report_state, "Markdown export enabled")
with metric_cols[3]:
    metric_card("Review", feedback_state, "Critic score and suggestions")
st.markdown("</div>", unsafe_allow_html=True)

st.markdown(
    """
<div class="workbench-title">
    <h2>Research workbench</h2>
    <span>Topic input + pipeline monitor</span>
</div>
""",
    unsafe_allow_html=True,
)

col_input, col_gap, col_pipeline = st.columns([5, 0.4, 4])

with col_input:
    st.markdown(
        """
<div class="workspace-card">
    <div class="input-title">New research request</div>
    <div class="input-copy">
        Use a precise topic. Include timeframe, industry, region, or audience when it matters.
    </div>
</div>
""",
        unsafe_allow_html=True,
    )
    topic = st.text_input(
        "Research Topic",
        placeholder="Example: AI agents in healthcare diagnostics in 2026",
        value=st.session_state.last_topic,
    )
    run_button = st.button("Run Research Pipeline", use_container_width=True)
    st.markdown(
        """
<div class="chip-row">
    <span class="chip-label">EXAMPLES</span>
    <span class="chip">LLM agents in finance</span>
    <span class="chip">Fusion energy progress</span>
    <span class="chip">CRISPR clinical trials</span>
</div>
<div class="workspace-note">
    The UI can run independently, but model calls still require valid OpenAI API quota and billing.
</div>
""",
        unsafe_allow_html=True,
    )

with col_pipeline:
    st.markdown('<div class="section-heading">Pipeline monitor</div>', unsafe_allow_html=True)
    step_card("01", "Search Agent", step_state("search"), "Finds recent, reliable web information")
    step_card("02", "Reader Agent", step_state("reader"), "Selects and scrapes a useful source")
    step_card("03", "Writer Chain", step_state("writer"), "Turns research into a structured report")
    step_card("04", "Critic Chain", step_state("critic"), "Reviews, scores, and suggests improvements")

if run_button:
    cleaned_topic = topic.strip()
    if not cleaned_topic:
        st.warning("Please enter a research topic first.")
    else:
        st.session_state.results = {}
        st.session_state.running = True
        st.session_state.done = False
        st.session_state.current_step = "search"
        st.session_state.error = None
        st.session_state.last_topic = cleaned_topic

        try:
            run_pipeline_steps(cleaned_topic)
            st.success("Research pipeline completed.")
        except RateLimitError as exc:
            st.session_state.running = False
            st.session_state.current_step = None
            st.session_state.error = str(exc)
            st.error("OpenAI API quota error.")
            st.info(
                "Your Streamlit UI is working, but the backend still needs OpenAI API billing or available credits."
            )
        except Exception as exc:
            st.session_state.running = False
            st.session_state.current_step = None
            st.session_state.error = str(exc)
            st.error("The research pipeline failed.")

if st.session_state.error:
    with st.expander("Technical details"):
        st.code(st.session_state.error)

results = st.session_state.results

if results:
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">Research output</div>', unsafe_allow_html=True)

    if "search" in results:
        with st.expander("Search Results", expanded=False):
            raw_panel("Search Agent Output", results["search"])

    if "reader" in results:
        with st.expander("Scraped Content", expanded=False):
            raw_panel("Reader Agent Output", results["reader"])

    if "writer" in results:
        st.markdown(
            """
<div class="result-card report">
    <div class="panel-label orange">Final Research Report</div>
</div>
""",
            unsafe_allow_html=True,
        )
        st.markdown(results["writer"])
        st.download_button(
            label="Download Report (.md)",
            data=results["writer"],
            file_name=f"research_report_{int(time.time())}.md",
            mime="text/markdown",
            use_container_width=True,
        )

    if "critic" in results:
        st.markdown(
            """
<div class="result-card feedback">
    <div class="panel-label green">Critic Feedback</div>
</div>
""",
            unsafe_allow_html=True,
        )
        st.markdown(results["critic"])
elif not st.session_state.error:
    st.info("Enter a topic and run the pipeline to see the report here.")

st.markdown(
    """
<div class="notice">
    ResearchMind | LangChain multi-agent pipeline | Streamlit interface
</div>
""",
    unsafe_allow_html=True,
)
