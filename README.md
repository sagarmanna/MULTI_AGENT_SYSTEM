# ResearchMind - Multi-Agent Research System

ResearchMind is a Streamlit-based multi-agent research assistant built with LangChain. It searches the web, scrapes relevant content, drafts a research report, and reviews the final output with a critic chain.

## Live App

Try the deployed app here:

[https://multiagentsystem9.streamlit.app/](https://multiagentsystem9.streamlit.app/)

Demo : https://www.loom.com/share/9a4be512837d4850bbfa33e41565cb48

## Features

- Multi-agent research workflow
- Web search with Tavily
- URL scraping with BeautifulSoup
- Report generation with LangChain
- Critic feedback and scoring
- Streamlit dashboard UI
- Markdown report download
- Friendly API error handling

## Tech Stack

- Python
- Streamlit
- LangChain
- LangGraph
- OpenAI API
- Tavily API
- BeautifulSoup
- Requests

## Project Structure

```text
MULTI_AGENT_SYSTEM/
├── app.py              # Streamlit UI
├── agents.py           # LLM, agents, writer chain, critic chain
├── tools.py            # Tavily search and URL scraping tools
├── pipeline.py         # Terminal pipeline runner
├── requirements.txt    # Python dependencies
├── .gitignore          # Ignored local files and secrets
└── README.md
```

## How It Works

1. **Search Agent** finds recent and reliable information about the topic.
2. **Reader Agent** selects a relevant URL and scrapes deeper content.
3. **Writer Chain** creates a structured research report.
4. **Critic Chain** reviews the report and provides feedback.

## Local Setup

Clone the repository:

```powershell
git clone https://github.com/sagarmanna/MULTI_AGENT_SYSTEM.git
cd MULTI_AGENT_SYSTEM
```

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\activate
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Create a `.env` file:

```env
OPENAI_API_KEY=your_openai_api_key
TAVILY_API_KEY=your_tavily_api_key
```

Run the Streamlit app:

```powershell
streamlit run app.py
```

Or run with the project virtual environment directly:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## Streamlit Cloud Secrets

For deployment on Streamlit Community Cloud, add secrets in TOML format:

```toml
OPENAI_API_KEY = "your_openai_api_key"
TAVILY_API_KEY = "your_tavily_api_key"
```

Do not commit `.env` or API keys to GitHub.

## Terminal Pipeline

You can also run the backend pipeline directly:

```powershell
python pipeline.py
```

## Notes

- OpenAI API usage requires active API billing or available credits.
- ChatGPT Plus or Pro does not automatically provide OpenAI API credits.
- Tavily requires a valid Tavily API key for search.

## Repository

[https://github.com/sagarmanna/MULTI_AGENT_SYSTEM](https://github.com/sagarmanna/MULTI_AGENT_SYSTEM)
