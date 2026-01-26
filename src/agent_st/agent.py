from langchain_core.tools import tool
from langchain_qdrant import QdrantVectorStore
from langchain_openai.embeddings import OpenAIEmbeddings
from langchain_openai.chat_models import ChatOpenAI
from qdrant_client import QdrantClient
from langfuse import Langfuse
from langfuse.langchain import CallbackHandler
from dotenv import load_dotenv
import os
from langchain.agents import create_agent
from pydantic import BaseModel, Field

load_dotenv()

lf = Langfuse()
langfuse_handler = CallbackHandler()

qdrant_client = QdrantClient(
    url=os.getenv("QDRANT_URL"),
    api_key=os.getenv("QDRANT_API_KEY"),
)
        
embeddings = OpenAIEmbeddings(
    model=os.getenv("EMBEDDING_MODEL"),
    openai_api_key=os.getenv("OPENAI_API_KEY")
)

model = ChatOpenAI(
    model=os.getenv("LLM_MODEL"),
    openai_api_key=os.getenv("OPENAI_API_KEY"),
)

class AgentInput(BaseModel):
    """Input for agents."""
    query: str = Field(description="Search query from user")
    history: str = Field(description="summary of chat history")

# ============================================================================
# HELPER FUNCTIONS (NO DECORATORS)
# ============================================================================

def get_vector_store():
    """Get vector store instance."""
    return QdrantVectorStore(
        client=qdrant_client,
        collection_name=os.getenv("QDRANT_COLLECTION_NAME"),
        embedding=embeddings,
    )

def search_candidates(query: str, k: int = 5) -> str:
    """Search for candidates and return formatted results."""
    vector_store = get_vector_store()
    docs = vector_store.similarity_search_with_score(query, k=k)
    
    if docs:
        formatted_results = []
        for idx, (doc, score) in enumerate(docs, 1):
            formatted_results.append(f"""
Resume {idx}:
- ID: {doc.metadata.get('row_index', 'N/A')}
- Category: {doc.metadata.get('category', 'N/A')}
- Relevance Score: {score:.3f}
- Content Preview: {doc.page_content[:300]}...
""")
        return "\n".join(formatted_results)
    return "No relevant documents found."

def analyze_candidates(query: str, k: int = 5) -> str:
    """Analyze candidates for skill comparison."""
    vector_store = get_vector_store()
    docs = vector_store.similarity_search_with_score(query, k=k)
    
    if docs:
        formatted_data = []
        for idx, (doc, score) in enumerate(docs, 1):
            formatted_data.append(f"""
Candidate {idx} (ID: {doc.metadata.get('row_index', 'N/A')}):
{doc.page_content[:600]}...
""")
        return "\n".join(formatted_data)
    return "No relevant documents found."

def rank_candidates(query: str, k: int = 10) -> str:
    """Rank candidates with intelligent scoring."""
    vector_store = get_vector_store()
    docs = vector_store.similarity_search_with_score(query, k=k)
    
    if not docs:
        return "No candidates found for ranking."
    
    # Build ranking prompt
    candidates_text = ""
    for idx, (doc, score) in enumerate(docs, 1):
        candidates_text += f"""
Candidate {idx}:
- ID: {doc.metadata.get('row_index', 'N/A')}
- Category: {doc.metadata.get('category', 'N/A')}
- Search Relevance: {score:.3f}
- Resume: {doc.page_content[:800]}...

---
"""
    
    ranking_prompt = f"""Analyze and rank these candidates based on: "{query}"

{candidates_text}

Provide a ranking with:
1. Rank position (1st, 2nd, 3rd, etc.)
2. Candidate ID
3. Overall Score (0-10)
4. Key strengths
5. Brief justification

Format as a clear ranked list."""
    
    result = model.invoke(ranking_prompt)
    return result.content

# ============================================================================
# AGENTS WITH TOOLS
# ============================================================================

# Create tools for specialized agents
@tool
def search_resume_tool(query: str, k: int = 5) -> str:
    """Search for relevant candidate resumes."""
    return search_candidates(query, k)

@tool
def skill_analyze_tool(query: str, k: int = 5) -> str:
    """Analyze and compare skills of candidates."""
    return analyze_candidates(query, k)

# Create specialized agents
lf_resume_search = lf.get_prompt("resume_search_agent")
resume_search_agent = create_agent(
    model=model,
    tools=[search_resume_tool],
    system_prompt=lf_resume_search.prompt
)

lf_skill_analyze = lf.get_prompt("skill_analyze_agent")
skill_analyze_agent = create_agent(
    model=model,
    tools=[skill_analyze_tool],
    system_prompt=lf_skill_analyze.prompt
)

# ============================================================================
# SUPERVISOR TOOLS
# ============================================================================

@tool(args_schema=AgentInput)
def search_resume(query: str, history: str) -> str:
    """Search for candidates. Use when user wants to find/search candidates."""
    result = resume_search_agent.invoke({
        "messages": [{"role": "user", "content": query + " history: " + history}]
    }, config={"callbacks": [langfuse_handler]})
    return result["messages"][-1].text

@tool(args_schema=AgentInput)
def skill_analyze(query: str, history: str) -> str:
    """Analyze skills and create comparisons. Use when user asks about skills or comparisons."""
    result = skill_analyze_agent.invoke({
        "messages": [{"role": "user", "content": query + " history: " + history}]
    }, config={"callbacks": [langfuse_handler]})
    return result["messages"][-1].text

@tool
def candidate_rank(query: str, k: int = 10) -> str:
    """Rank and score candidates. Use when user wants to rank, score, or find top N candidates.
    
    Examples:
    - "Rank Python developers"
    - "Who are the top 5 data scientists?"
    - "Score candidates by experience"
    """
    return rank_candidates(query, k)

# ============================================================================
# SUPERVISOR AGENT
# ============================================================================

lf_supervisor = lf.get_prompt("supervisor_agent")
supervisor_agent = create_agent(
    model=model,
    tools=[search_resume, skill_analyze, candidate_rank],
    system_prompt=lf_supervisor.prompt
)