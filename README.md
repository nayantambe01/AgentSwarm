# 🤖 AgentSwarm: Autonomous Multi-Agent Research Team

**AgentSwarm** is a local, privacy-focused AI orchestration system that mimics a human editorial team. It uses a graph-based architecture (**LangGraph**) to coordinate multiple AI agents that search the web, draft content, and rigorously peer-review each other's work before final submission.

Unlike standard "one-shot" AI tools (like ChatGPT), AgentSwarm employs a **Self-Correction Loop**: if the Editor agent rejects a draft, the Writer agent must revise it based on specific feedback, ensuring higher factual accuracy and depth.

---

## 🧠 Architecture
The system is built on a **State Graph** where agents pass a shared memory object (`State`) between nodes.

```mermaid
graph LR
    Start --> Researcher
    Researcher --> Writer
    Writer --> Editor
    Editor -- "Needs Revision" --> Writer
    Editor -- "Approved" --> End
```

* **🕵️ Researcher:** Uses `DuckDuckGo` to perform live web searches for real-time data.
* **✍️ Writer:** Synthesizes raw data into a structured Markdown report using `Llama 3`.
* **🧐 Editor:** Reviews the draft for clarity, depth, and formatting. If unsatisfactory, it loops back to the Writer with specific feedback.

---

## 🛠️ Tech Stack
* **Language:** Python 3.10+
* **Orchestration:** [LangGraph](https://langchain-ai.github.io/langgraph/) (Stateful Multi-Agent Workflows)
* **LLM Engine:** Groq API (Llama 3.3-70b Versatile) - *Selected for high speed (300+ tokens/s) and low latency.*
* **Tools:** DuckDuckGoSearchRun (Web Search)
* **Security:** `python-dotenv` for API key management.

---

## 🚀 Installation & Setup

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/AgentSwarm.git
cd AgentSwarm
```

### 2. Set Up Virtual Environment
Isolate dependencies to keep your system clean.
```bash
# Windows
python -m venv venv
.\venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install langchain langchain-groq langgraph duckduckgo-search python-dotenv
```

### 4. Configure API Keys
1.  Create a `.env` file in the root directory.
2.  Add your Groq API key (Get a free key at [console.groq.com](https://console.groq.com)):
    ```env
    GROQ_API_KEY=gsk_your_key_here_...
    ```

---

## 💻 Usage

Run the main script to start the interactive session:

```bash
python main.py
```

**The Loop:**
1.  Enter a topic (e.g., *"Latest advancements in Solid State Batteries"*).
2.  Watch the agents collaborate in the terminal.
3.  If the Editor rejects the draft, you will see the `🔄 Looping back!` message.
4.  Once approved, the final report is printed and saved.

### Output
Reports are automatically saved to the `/reports` directory with timestamps:
> `reports/Solid_State_Batteries_2025-12-25_14-30.md`

---

## 📂 Project Structure
```text
AgentSwarm/
├── reports/            # Auto-generated storage for saved reports
├── venv/               # Virtual environment (ignored by Git)
├── .env                # API Keys (ignored by Git)
├── .gitignore          # Security settings
├── main.py             # Main application logic
└── README.md           # Project documentation
```

## 🔮 Future Improvements
* [ ] **Human-in-the-loop:** Allow the user to act as the "Editor" for final approval.
* [ ] **Streamlit UI:** Build a web frontend for easier interaction.
* [ ] **Multi-Model Support:** Use GPT-4 for the Editor and Llama 3 for the Writer to balance cost vs. intelligence.

---

**Author:** Nayan Tambe
*Built as a research initiative into Agentic Workflows.*