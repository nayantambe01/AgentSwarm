import os
import sys
import re
from datetime import datetime
from dotenv import load_dotenv
from typing import TypedDict
from langchain_groq import ChatGroq
from langchain_community.tools import DuckDuckGoSearchRun
from langgraph.graph import StateGraph, END

# --- CONFIGURATION & SECURITY ---
load_dotenv()
if not os.getenv("GROQ_API_KEY"):
    sys.exit("❌ CRITICAL ERROR: Missing API Key. Please set GROQ_API_KEY in .env")

# --- STATE DEFINITION ---
class AgentState(TypedDict):
    topic: str
    research_data: str
    draft_report: str
    feedback: str
    revision_count: int
    final_report: str

# --- TOOLS & MODELS ---
llm = ChatGroq(model_name="llama-3.3-70b-versatile", temperature=0)
search_tool = DuckDuckGoSearchRun()

# --- AGENT NODES ---

def researcher_node(state: AgentState):
    """
    Agent: Researches the topic using DuckDuckGo.
    """
    topic = state["topic"]
    print(f"\n1️⃣  RESEARCHER: Googling '{topic}'...")
    try:
        results = search_tool.run(topic)
    except Exception as e:
        results = f"Error: {e}"
    return {"research_data": results, "revision_count": 0}

def writer_node(state: AgentState):
    """
    Agent: Drafts or revises the report based on research and feedback.
    """
    topic = state["topic"]
    data = state["research_data"]
    feedback = state.get("feedback")
    
    if feedback:
        print(f"\n2️⃣  WRITER: Fixing the draft based on feedback...")
        prompt = f"""
        You are a Technical Writer.
        Refine the following draft based on the Editor's feedback.
        
        FEEDBACK TO ADDRESS: {feedback}
        ORIGINAL DATA: {data}
        
        Return only the revised report.
        """
    else:
        print(f"\n2️⃣  WRITER: Drafting the initial report...")
        prompt = f"""
        You are a Technical Writer. Write a summary on '{topic}' using this data:
        {data}
        Return a clean Markdown report.
        """
    
    response = llm.invoke(prompt)
    return {"draft_report": response.content, "revision_count": state.get("revision_count", 0) + 1}

def editor_node(state: AgentState):
    """
    Agent: reviews the draft for quality and completeness.
    """
    draft = state["draft_report"]
    print(f"\n3️⃣  EDITOR: Reviewing draft (Iteration {state['revision_count']})...")
    
    prompt = f"""
    You are a strict Editor. Review this draft.
    
    DRAFT:
    {draft}
    
    Instructions:
    - If the draft is comprehensive and clear, reply with exactly: "APPROVE"
    - If it is missing details, too short, or has formatting errors, reply with: "REVISE: [Your specific feedback here]"
    """
    response = llm.invoke(prompt)
    content = response.content
    
    if "APPROVE" in content:
        return {"final_report": draft, "feedback": None}
    else:
        return {"feedback": content.replace("REVISE:", "").strip()}

# --- LOGIC CONTROL ---
def should_continue(state: AgentState):
    """
    Router: Decides whether to loop back to Writer or end the process.
    """
    feedback = state.get("feedback")
    count = state["revision_count"]
    
    # Max revisions check
    if count >= 3:
        print("⚠️  Loop limit reached. Finalizing report.")
        return "end"
    
    if feedback:
        print(f"🔄  Looping back! Feedback: {feedback[:50]}...")
        return "continue"
    else:
        print("✅  Draft Approved!")
        return "end"

# --- GRAPH CONSTRUCTION ---
workflow = StateGraph(AgentState)
workflow.add_node("Researcher", researcher_node)
workflow.add_node("Writer", writer_node)
workflow.add_node("Editor", editor_node)

workflow.set_entry_point("Researcher")
workflow.add_edge("Researcher", "Writer")
workflow.add_edge("Writer", "Editor")

workflow.add_conditional_edges(
    "Editor",
    should_continue,
    {
        "continue": "Writer",
        "end": END
    }
)

app = workflow.compile()

# --- UTILITIES ---
def save_report(topic, content):
    if not os.path.exists("reports"): os.makedirs("reports")
    safe_topic = re.sub(r'[^\w\s-]', '', topic).strip().replace(' ', '_')
    filename = f"reports/{safe_topic}_{datetime.now().strftime('%Y-%m-%d_%H-%M')}.md"
    with open(filename, "w", encoding="utf-8") as f: f.write(content)
    return filename

# --- MAIN EXECUTION ---
if __name__ == "__main__":
    print("🤖 SMART SWARM (Production Mode)")
    while True:
        topic = input("\n🔎 Topic: ")
        if topic.lower() in ['q', 'quit']: break
        
        result = app.invoke({"topic": topic})
        final = result.get("final_report") or result["draft_report"]
        
        print("\n" + "="*50)
        print(final)
        print("="*50)
        print(f"💾 Saved: {save_report(topic, final)}")