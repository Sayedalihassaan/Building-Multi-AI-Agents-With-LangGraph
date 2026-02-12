# 🧠 Multi-Agent AI Studio

> A production-grade multi-agent AI pipeline built with **LangGraph** + **LangChain**, featuring a professional **Streamlit** UI.  
> Agents collaborate through a Plan → Research → Write → Critique → Finalize loop to produce high-quality, well-reasoned answers.

---

## ✨ Features

| Feature | Details |
|---|---|
| 🗺️ **Planner Agent** | Decomposes any question into structured steps, identifies risks, and defines output headings |
| 🔬 **Researcher Agent** | Synthesizes knowledge across cost, speed, privacy, reliability, compliance, and more |
| ✍️ **Writer Agent** | Produces a structured, actionable draft using the plan and research notes |
| 🔍 **Critic Agent** | Reviews the draft with structured feedback and scores it 0–100 |
| 🏁 **Finalizer Agent** | Polishes the final answer, incorporating critique fixes |
| 🔁 **Auto-Revision Loop** | Automatically re-drafts if the quality score falls below your threshold |
| 🎨 **Streamlit UI** | Dark-themed, professional GUI with real-time pipeline visualization |
| ⬇️ **Export** | Download the final answer as Markdown or full report as JSON |

---

## 🏗️ Architecture

```
User Question
      │
      ▼
 ┌─────────┐     ┌────────────┐     ┌────────┐
 │ Planner │────▶│ Researcher │────▶│ Writer │
 └─────────┘     └────────────┘     └────┬───┘
                                         │
                                         ▼
                                    ┌─────────┐
                                    │  Critic │◀──── score < threshold?
                                    └────┬────┘           │
                                         │                │ re-draft
                                         │ score ≥ threshold
                                         ▼
                                   ┌───────────┐
                                   │ Finalizer │
                                   └─────┬─────┘
                                         │
                                         ▼
                                   Final Answer
```

The conditional edge after **Critic** checks:
- `iteration >= max_iterations` → **finalize** (safety cap)
- `score < threshold` → **revise** (re-run Writer)
- `score >= threshold` → **finalize**

---

## 📁 Project Structure

```
multi-agent-studio/
├── app.py                     # Streamlit GUI (main entry point)
├── main.py                    # CLI entry point
├── .env                       # Environment variables
├── requirements.txt           # Python dependencies
├── README.md
└── agents/
    ├── __init__.py
    ├── multi_agent_graph.py   # LangGraph pipeline definition
    └── prompts.py             # System prompts for all agents
```

---

## 🚀 Quick Start

### 1. Clone & install

```bash
git clone <your-repo-url>
cd multi-agent-studio

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

### 2. Configure environment

Copy `.env.example` to `.env` and fill in your keys:

```bash
cp .env.example .env
```

```env
# Required: OpenRouter API Key (https://openrouter.ai)
OPENAI_API_KEY=sk-or-v1-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# Optional: LangSmith tracing (https://smith.langchain.com)
LANGSMITH_API_KEY=lsv2_pt_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
LANGCHAIN_TRACING_V2=true
LANGCHAIN_PROJECT=Multi-AI-Agent-With-LangGraph
LANGCHAIN_ENDPOINT=https://api.smith.langchain.com
```

### 3. Launch the Streamlit UI

```bash
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

### 4. (Optional) Run via CLI

```bash
python main.py
```

---

## 📦 Requirements

```txt
streamlit>=1.35.0
langchain>=0.2.0
langchain-openai>=0.1.0
langchain-core>=0.2.0
langgraph>=0.1.0
crewai>=0.28.0
pydantic>=2.0.0
python-dotenv>=1.0.0
openai>=1.30.0
```

Save to `requirements.txt` and install with `pip install -r requirements.txt`.

---

## 🎛️ UI Guide

### Sidebar

| Setting | Description |
|---|---|
| **API Key** | Your OpenRouter key (stored in session only) |
| **Max Iterations** | How many revision cycles the Writer+Critic loop can run (1–5) |
| **Quality Threshold** | Critic score below this triggers a re-draft (50–100) |
| **Model** | Switch between GPT-4o-mini, GPT-4o, Claude Haiku/Sonnet |
| **Example Questions** | Pre-loaded prompts to demo the pipeline |

### Main Panel

1. **Pipeline Chips** — live status: active agent glows, done agents turn teal
2. **Question Box** — enter any complex, multi-faceted question
3. **Run Button** — kicks off the full agent graph
4. **Agent Cards** — each agent's output in expandable sections
5. **Metric Tiles** — iterations, max iterations, final score, plan steps
6. **Final Answer** — polished result with Markdown rendering
7. **Download Buttons** — export as `.md` or `.json`

---

## 🔧 Customization

### Add a new agent

1. Define the node function in `agents/multi_agent_graph.py`
2. Add the system prompt to `agents/prompts.py`
3. Register the node and edge in `build_app()`
4. Add the agent chip to `AGENTS` list in `app.py`

### Tune the critic loop

```python
# In app.py sidebar
quality_threshold = st.slider("Quality Threshold", 50, 100, 80)

# Or hard-code in multi_agent_graph.py
if score < 80:
    return "revise"
```

### Switch models

The model is configurable per-run from the sidebar dropdown. To change the default, edit `multi_agent_graph.py`:

```python
llm = ChatOpenAI(
    model="openai/gpt-4o",   # change here
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url="https://openrouter.ai/api/v1",
    temperature=0.0
)
```

---

## 🔍 LangSmith Tracing

When `LANGCHAIN_TRACING_V2=true` is set, every run is traced in LangSmith automatically. You can inspect:

- Token usage per node
- Latency breakdown
- Input/output at each step
- Full run diffs across iterations

Visit [smith.langchain.com](https://smith.langchain.com) → your project → **Multi-AI-Agent-With-LangGraph**.

---

## 🤔 FAQ

**Q: Can I use OpenAI directly instead of OpenRouter?**  
A: Yes. Change `base_url` to `https://api.openai.com/v1` and set `model="gpt-4o-mini"` (without the `openai/` prefix).

**Q: Why does the Critic loop run more than `max_iterations`?**  
A: It won't — `iteration >= max_iterations` is a hard cap regardless of score.

**Q: Can I add web search to the Researcher?**  
A: Yes. Integrate `DuckDuckGoSearchRun` or `TavilySearchResults` from LangChain tools and call them inside `researcher_node`.

**Q: How do I deploy this?**  
A: `streamlit run app.py` works for local use. For production, deploy on [Streamlit Community Cloud](https://streamlit.io/cloud), Railway, or any container platform — just ensure your `.env` secrets are set as environment variables.

---

## 📜 License

MIT — free to use, modify, and distribute.

---

<div align="center">
  Built with ❤️ using LangGraph · LangChain · Streamlit · OpenRouter
</div>
