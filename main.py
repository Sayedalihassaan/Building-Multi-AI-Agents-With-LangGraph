import streamlit as st
import os
import time
import json
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

# ─── Page Config ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Multi-Agent AI Studio",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:ital,wght@0,300;0,400;0,500;1,300&display=swap');

/* ── Root palette ── */
:root {
    --bg:        #0b0d14;
    --surface:   #111320;
    --surface2:  #181c2e;
    --border:    #252a45;
    --accent1:   #5b6cff;
    --accent2:   #00e5c3;
    --accent3:   #ff5e84;
    --text:      #e8eaf0;
    --muted:     #7a80a0;
    --radius:    12px;
}

/* ── Global reset ── */
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background-color: var(--bg);
    color: var(--text);
}

/* ── Hide Streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 1.5rem 2rem 2rem; max-width: 1400px; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid var(--border);
}
[data-testid="stSidebar"] .stMarkdown h1,
[data-testid="stSidebar"] .stMarkdown h2,
[data-testid="stSidebar"] .stMarkdown h3 {
    font-family: 'Syne', sans-serif;
    color: var(--accent2);
}

/* ── Main heading ── */
.hero-title {
    font-family: 'Syne', sans-serif;
    font-size: 2.6rem;
    font-weight: 800;
    background: linear-gradient(135deg, #5b6cff 0%, #00e5c3 60%, #ff5e84 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    line-height: 1.1;
    letter-spacing: -0.03em;
    margin-bottom: 0.3rem;
}
.hero-sub {
    font-size: 1rem;
    color: var(--muted);
    margin-bottom: 1.5rem;
    font-weight: 300;
}

/* ── Pipeline chips ── */
.pipeline-row {
    display: flex;
    align-items: center;
    gap: 6px;
    flex-wrap: wrap;
    margin-bottom: 1.8rem;
}
.chip {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 5px 14px;
    border-radius: 999px;
    font-family: 'Syne', sans-serif;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.04em;
    border: 1px solid var(--border);
    background: var(--surface2);
    color: var(--muted);
    transition: all 0.3s ease;
}
.chip.active {
    background: linear-gradient(135deg, #5b6cff22, #00e5c322);
    border-color: var(--accent1);
    color: var(--accent2);
    box-shadow: 0 0 12px #5b6cff44;
}
.chip.done  { border-color: var(--accent2); color: var(--accent2); background: #00e5c310; }
.chip.error { border-color: var(--accent3); color: var(--accent3); background: #ff5e8410; }
.arrow { color: var(--muted); font-size: 0.85rem; }

/* ── Agent cards ── */
.agent-card {
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1.2rem 1.4rem;
    margin-bottom: 1rem;
    transition: border-color 0.3s;
}
.agent-card:hover { border-color: var(--accent1); }
.agent-card-header {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 0.7rem;
}
.agent-badge {
    font-family: 'Syne', sans-serif;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.07em;
    text-transform: uppercase;
    padding: 2px 10px;
    border-radius: 4px;
}
.badge-planner    { background: #5b6cff22; color: #7a8bff; border: 1px solid #5b6cff55; }
.badge-researcher { background: #00e5c322; color: #00e5c3; border: 1px solid #00e5c355; }
.badge-writer     { background: #ff9f4322; color: #ffb566; border: 1px solid #ff9f4355; }
.badge-critic     { background: #ff5e8422; color: #ff7ea0; border: 1px solid #ff5e8455; }
.badge-finalizer  { background: #a855f722; color: #c084fc; border: 1px solid #a855f755; }

/* ── Score meter ── */
.score-bar-wrap { margin-top: 0.6rem; }
.score-label {
    font-size: 0.8rem; color: var(--muted);
    display: flex; justify-content: space-between; margin-bottom: 4px;
}
.score-bar-bg {
    background: var(--border);
    border-radius: 999px; height: 6px; overflow: hidden;
}
.score-bar-fill {
    height: 100%; border-radius: 999px;
    transition: width 0.8s ease;
}

/* ── Final answer box ── */
.final-box {
    background: linear-gradient(145deg, #111320, #181c2e);
    border: 1px solid var(--accent1);
    border-radius: var(--radius);
    padding: 1.6rem 1.8rem;
    box-shadow: 0 0 30px #5b6cff1a;
    margin-top: 1rem;
}
.final-box h3 {
    font-family: 'Syne', sans-serif;
    color: var(--accent2);
    margin-bottom: 0.8rem;
    font-size: 1rem;
    letter-spacing: 0.05em;
    text-transform: uppercase;
}

/* ── Metric tiles ── */
.metric-row { display: flex; gap: 12px; margin-bottom: 1.4rem; flex-wrap: wrap; }
.metric-tile {
    flex: 1; min-width: 120px;
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 0.9rem 1rem;
    text-align: center;
}
.metric-tile .val {
    font-family: 'Syne', sans-serif;
    font-size: 2rem; font-weight: 800;
    background: linear-gradient(135deg, var(--accent1), var(--accent2));
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
}
.metric-tile .lbl { font-size: 0.73rem; color: var(--muted); margin-top: 2px; text-transform: uppercase; letter-spacing: 0.05em; }

/* ── Input & button overrides ── */
.stTextArea textarea {
    background: var(--surface2) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius) !important;
    color: var(--text) !important;
    font-family: 'DM Sans', sans-serif !important;
}
.stTextArea textarea:focus {
    border-color: var(--accent1) !important;
    box-shadow: 0 0 0 2px #5b6cff33 !important;
}
div[data-testid="stButton"] button {
    width: 100%;
    background: linear-gradient(135deg, var(--accent1), #3b4dd4) !important;
    color: #fff !important;
    border: none !important;
    border-radius: var(--radius) !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    letter-spacing: 0.06em !important;
    padding: 0.75rem 1.5rem !important;
    font-size: 0.95rem !important;
    transition: all 0.2s ease !important;
}
div[data-testid="stButton"] button:hover {
    transform: translateY(-1px);
    box-shadow: 0 6px 20px #5b6cff55 !important;
}

/* ── Slider ── */
[data-testid="stSlider"] .st-bf { background: var(--accent1) !important; }

/* ── Expander ── */
.streamlit-expanderHeader {
    background: var(--surface2) !important;
    border-radius: var(--radius) !important;
    color: var(--text) !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 600 !important;
}

/* ── Separator ── */
hr { border-color: var(--border) !important; margin: 1.2rem 0 !important; }

/* ── Code / JSON ── */
code, pre {
    font-size: 0.82rem !important;
    background: var(--bg) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    color: var(--accent2) !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: var(--bg); }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 999px; }
::-webkit-scrollbar-thumb:hover { background: var(--accent1); }
</style>
""", unsafe_allow_html=True)


# ─── Helpers ─────────────────────────────────────────────────────────────────
AGENTS = ["Planner", "Researcher", "Writer", "Critic", "Finalizer"]

def score_color(score: int) -> str:
    if score >= 80: return "#00e5c3"
    if score >= 55: return "#ffb566"
    return "#ff5e84"

def render_pipeline(active: Optional[str] = None, done: list = [], error: Optional[str] = None):
    icons = {"Planner": "🗺️", "Researcher": "🔬", "Writer": "✍️", "Critic": "🔍", "Finalizer": "🏁"}
    html = '<div class="pipeline-row">'
    for i, agent in enumerate(AGENTS):
        if error == agent:
            cls = "chip error"
        elif agent in done:
            cls = "chip done"
        elif agent == active:
            cls = "chip active"
        else:
            cls = "chip"
        html += f'<div class="{cls}">{icons[agent]} {agent}</div>'
        if i < len(AGENTS) - 1:
            html += '<span class="arrow">→</span>'
    html += "</div>"
    return html

def render_score_bar(score: int):
    color = score_color(score)
    return f"""
    <div class="score-bar-wrap">
        <div class="score-label"><span>Quality Score</span><span style="color:{color};font-weight:700">{score}/100</span></div>
        <div class="score-bar-bg"><div class="score-bar-fill" style="width:{score}%;background:{color};"></div></div>
    </div>"""

def render_metrics(iteration: int, max_iter: int, score: Optional[int], steps: int):
    score_val = f"{score}" if score is not None else "—"
    color = score_color(score) if score is not None else "#7a80a0"
    return f"""
    <div class="metric-row">
        <div class="metric-tile"><div class="val">{iteration}</div><div class="lbl">Iterations</div></div>
        <div class="metric-tile"><div class="val">{max_iter}</div><div class="lbl">Max Iter</div></div>
        <div class="metric-tile"><div class="val" style="background:linear-gradient(135deg,{color},{color});-webkit-background-clip:text;-webkit-text-fill-color:transparent">{score_val}</div><div class="lbl">Final Score</div></div>
        <div class="metric-tile"><div class="val">{steps}</div><div class="lbl">Plan Steps</div></div>
    </div>"""


# ─── Sidebar ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚙️ Configuration")
    st.markdown("---")

    api_key = st.text_input(
        "OpenRouter API Key",
        value=os.getenv("OPENAI_API_KEY", ""),
        type="password",
        help="Paste your OpenRouter API key (sk-or-v1-...)",
    )
    if api_key:
        os.environ["OPENAI_API_KEY"] = api_key

    st.markdown("**Pipeline Settings**")
    max_iterations = st.slider("Max Revision Iterations", min_value=1, max_value=5, value=2)
    quality_threshold = st.slider("Quality Threshold (auto-finalize above)", min_value=50, max_value=100, value=80)

    st.markdown("---")
    st.markdown("**Model**")
    model_choice = st.selectbox(
        "LLM Model",
        ["openai/gpt-4o-mini", "openai/gpt-4o", "anthropic/claude-3-haiku", "anthropic/claude-3-5-sonnet"],
        index=0,
    )

    st.markdown("---")
    st.markdown("**Example Questions**")
    examples = [
        "Should a startup use open-source LLMs or closed models in 2026?",
        "What are the best practices for RAG pipelines in production?",
        "How should a fintech startup handle data privacy in 2026?",
        "Compare microservices vs monolith for a 5-person startup.",
    ]
    selected_example = st.selectbox("Load an example →", [""] + examples)

    st.markdown("---")
    st.markdown("""
    <div style='font-size:0.75rem; color:#7a80a0; line-height:1.6'>
    🧠 <b>Multi-Agent Pipeline</b><br>
    Planner → Researcher → Writer → Critic → Finalizer<br><br>
    Built with <b>LangGraph</b> + <b>LangChain</b>
    </div>
    """, unsafe_allow_html=True)


# ─── Main Layout ─────────────────────────────────────────────────────────────
col_title, col_status = st.columns([3, 1])
with col_title:
    st.markdown('<div class="hero-title">Multi-Agent AI Studio</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-sub">Plan → Research → Write → Critique → Finalize · Powered by LangGraph</div>', unsafe_allow_html=True)

# Pipeline display (static at start)
pipeline_placeholder = st.empty()
pipeline_placeholder.markdown(render_pipeline(), unsafe_allow_html=True)

# Question input
question = st.text_area(
    "Your Question",
    value=selected_example if selected_example else "Should a startup use open-source LLMs or closed models in 2026? Consider cost, speed, privacy, and reliability.",
    height=100,
    placeholder="Ask a complex, multi-faceted question...",
)

run_col, clear_col = st.columns([3, 1])
with run_col:
    run_btn = st.button("🚀  Run Multi-Agent Pipeline", use_container_width=True)
with clear_col:
    clear_btn = st.button("🗑️  Clear", use_container_width=True)

if clear_btn:
    st.session_state.pop("last_result", None)
    st.rerun()

st.markdown("---")

# ─── Run Pipeline ────────────────────────────────────────────────────────────
if run_btn:
    if not os.getenv("OPENAI_API_KEY"):
        st.error("❌  Please enter your OpenRouter API key in the sidebar.")
        st.stop()
    if not question.strip():
        st.warning("⚠️  Please enter a question.")
        st.stop()

    # Patch the quality threshold dynamically into should_revise
    import agents.multi_agent_graph as mag_module
    _orig_should_revise = mag_module.should_revise

    def patched_should_revise(state):
        critique = state.get("critique") or {}
        score = int(critique.get("score", 100))
        iteration = int(state.get("iteration", 0))
        max_iter = int(state.get("max_iterations", 0))
        if iteration >= max_iter:
            return "finalize"
        if score < quality_threshold:
            return "revise"
        return "finalize"

    mag_module.should_revise = patched_should_revise

    # Also patch model if different
    if model_choice != "openai/gpt-4o-mini":
        from langchain_openai import ChatOpenAI
        mag_module.llm = ChatOpenAI(
            model=model_choice,
            api_key=os.getenv("OPENAI_API_KEY"),
            base_url="https://openrouter.ai/api/v1",
            temperature=0.0,
        )

    from agents.multi_agent_graph import build_app

    # ── Step containers ──
    metrics_ph  = st.empty()
    pipeline_ph = st.empty()

    planner_ph    = st.empty()
    researcher_ph = st.empty()
    writer_ph     = st.empty()
    critic_ph     = st.empty()
    final_ph      = st.empty()

    def show_pipeline(active=None, done=[], error=None):
        pipeline_ph.markdown(render_pipeline(active, done, error), unsafe_allow_html=True)

    done_agents = []
    t_start = time.time()

    try:
        app = build_app()
        initial_state = {
            "question": question,
            "plan": None,
            "research_notes": [],
            "draft": None,
            "critique": None,
            "iteration": 0,
            "max_iterations": max_iterations,
        }

        # ── Planner ──
        show_pipeline(active="Planner", done=done_agents)
        with st.spinner("🗺️ Planner is creating a strategy..."):
            from agents.multi_agent_graph import planner_node
            state = {**initial_state}
            state = planner_node(state)

        done_agents.append("Planner")
        show_pipeline(active="Researcher", done=done_agents)

        plan = state.get("plan", {})
        steps_count = len(plan.get("steps", []))

        with planner_ph.container():
            st.markdown('<div class="agent-card"><div class="agent-card-header"><span class="agent-badge badge-planner">Planner</span></div>', unsafe_allow_html=True)
            with st.expander("📋 View Plan", expanded=False):
                if plan.get("steps"):
                    st.markdown("**Steps**")
                    for i, s in enumerate(plan["steps"], 1):
                        st.markdown(f"`{i}.` {s}")
                if plan.get("key_risks"):
                    st.markdown("**Key Risks**")
                    for r in plan["key_risks"]:
                        st.markdown(f"⚠️ {r}")
                if plan.get("desired_output_structure"):
                    st.markdown("**Output Headings**")
                    for h in plan["desired_output_structure"]:
                        st.markdown(f"› {h}")
            st.markdown("</div>", unsafe_allow_html=True)

        # ── Researcher ──
        with st.spinner("🔬 Researcher is gathering insights..."):
            from agents.multi_agent_graph import researcher_node
            state = researcher_node(state)

        done_agents.append("Researcher")
        show_pipeline(active="Writer", done=done_agents)

        with researcher_ph.container():
            st.markdown('<div class="agent-card"><div class="agent-card-header"><span class="agent-badge badge-researcher">Researcher</span></div>', unsafe_allow_html=True)
            with st.expander(f"🔬 View Research Notes ({len(state['research_notes'])} points)", expanded=False):
                for note in state["research_notes"]:
                    if note:
                        st.markdown(f"• {note}")
            st.markdown("</div>", unsafe_allow_html=True)

        # ── Writer + Critic Loop ──
        iteration = 0
        current_score = None
        final_draft = None

        while True:
            with st.spinner(f"✍️ Writer is drafting (iteration {iteration + 1})..."):
                from agents.multi_agent_graph import writer_node
                state = writer_node(state)

            show_pipeline(active="Critic", done=done_agents)

            with st.spinner("🔍 Critic is reviewing..."):
                from agents.multi_agent_graph import critic_node
                state = critic_node(state)

            iteration = state.get("iteration", 1)
            critique = state.get("critique", {})
            current_score = critique.get("score", 0)

            # Show writer output
            done_agents_temp = done_agents + ["Writer", "Critic"]
            show_pipeline(active=None, done=done_agents_temp)

            with writer_ph.container():
                st.markdown('<div class="agent-card"><div class="agent-card-header"><span class="agent-badge badge-writer">Writer</span></div>', unsafe_allow_html=True)
                with st.expander(f"✍️ View Draft (Iteration {iteration})", expanded=False):
                    st.markdown(state.get("draft", ""))
                st.markdown("</div>", unsafe_allow_html=True)

            with critic_ph.container():
                st.markdown('<div class="agent-card"><div class="agent-card-header"><span class="agent-badge badge-critic">Critic</span></div>', unsafe_allow_html=True)
                with st.expander(f"🔍 View Critique — Score: {current_score}/100", expanded=False):
                    st.markdown(render_score_bar(current_score), unsafe_allow_html=True)
                    if critique.get("issues"):
                        st.markdown("**Issues**")
                        for issue in critique["issues"]:
                            st.markdown(f"🔴 {issue}")
                    if critique.get("missing_points"):
                        st.markdown("**Missing Points**")
                        for mp in critique["missing_points"]:
                            st.markdown(f"🟡 {mp}")
                    if critique.get("fix_instructions"):
                        st.markdown("**Fix Instructions**")
                        for fi in critique["fix_instructions"]:
                            st.markdown(f"✅ {fi}")
                    if critique.get("hallucination_risk"):
                        st.markdown("**Hallucination Risks**")
                        for hr in critique["hallucination_risk"]:
                            st.markdown(f"⚠️ {hr}")
                st.markdown("</div>", unsafe_allow_html=True)

            # Decide
            from agents.multi_agent_graph import should_revise as sr_fn
            decision = patched_should_revise(state)
            if decision == "finalize":
                break

        # ── Finalizer ──
        show_pipeline(active="Finalizer", done=done_agents_temp)
        with st.spinner("🏁 Finalizer is polishing the answer..."):
            from agents.multi_agent_graph import finalizer_node
            state = finalizer_node(state)

        all_done = ["Planner", "Researcher", "Writer", "Critic", "Finalizer"]
        show_pipeline(done=all_done)

        final_draft = state.get("draft", "")
        elapsed = round(time.time() - t_start, 1)

        # Metrics
        metrics_ph.markdown(render_metrics(iteration, max_iterations, current_score, steps_count), unsafe_allow_html=True)

        # Final answer
        with final_ph.container():
            st.markdown(f"""
            <div class="final-box">
                <h3>🏁 Final Answer</h3>
            </div>
            """, unsafe_allow_html=True)
            st.markdown(final_draft)
            st.caption(f"⏱️ Completed in {elapsed}s · {iteration} iteration(s) · Final score: {current_score}/100")

        # Save to session
        st.session_state["last_result"] = {
            "question": question,
            "plan": plan,
            "research_notes": state["research_notes"],
            "draft": final_draft,
            "critique": state.get("critique"),
            "iterations": iteration,
            "score": current_score,
            "elapsed": elapsed,
        }

    except Exception as e:
        show_pipeline(error="Planner")
        st.error(f"❌ Pipeline error: {str(e)}")
        with st.expander("🐛 Full Traceback"):
            import traceback
            st.code(traceback.format_exc(), language="python")

    finally:
        mag_module.should_revise = _orig_should_revise


# ─── Show Previous Result ─────────────────────────────────────────────────────
elif "last_result" in st.session_state and not run_btn:
    res = st.session_state["last_result"]
    st.markdown(render_metrics(res["iterations"], max_iterations, res["score"], len(res["plan"].get("steps", []))), unsafe_allow_html=True)
    pipeline_placeholder.markdown(render_pipeline(done=AGENTS), unsafe_allow_html=True)

    with st.expander("📋 Plan", expanded=False):
        st.json(res["plan"])

    with st.expander(f"🔬 Research Notes ({len(res['research_notes'])} points)", expanded=False):
        for note in res["research_notes"]:
            if note:
                st.markdown(f"• {note}")

    if res.get("critique"):
        with st.expander(f"🔍 Critique — Score {res['score']}/100", expanded=False):
            st.markdown(render_score_bar(res["score"]), unsafe_allow_html=True)
            st.json(res["critique"])

    st.markdown(f"""
    <div class="final-box">
        <h3>🏁 Final Answer</h3>
    </div>
    """, unsafe_allow_html=True)
    st.markdown(res["draft"])
    st.caption(f"⏱️ Completed in {res['elapsed']}s · {res['iterations']} iteration(s) · Final score: {res['score']}/100")

    col1, col2 = st.columns(2)
    with col1:
        st.download_button(
            "⬇️ Download Answer (Markdown)",
            data=res["draft"],
            file_name="multi_agent_answer.md",
            mime="text/markdown",
            use_container_width=True,
        )
    with col2:
        st.download_button(
            "⬇️ Download Full Report (JSON)",
            data=json.dumps(res, indent=2, ensure_ascii=False),
            file_name="multi_agent_report.json",
            mime="application/json",
            use_container_width=True,
        )