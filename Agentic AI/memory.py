from agno.agent import Agent
from agno.models.openai import OpenAIResponses
from agno.models.groq import Groq
from dotenv import load_dotenv
from agno.tools.duckduckgo import DuckDuckGoTools
from agno.db.sqlite import SqliteDb

load_dotenv()

db = SqliteDb(db_file = "agno.db")
db.clear_memories()

def build_agent():
    return Agent(
        model=Groq(id="qwen/qwen3.8-27b", max_tokens=800),
        description="You are programming teacher that writes code in C++!",
        markdown=True,                 # Format responses in markdown
        tools = [DuckDuckGoTools()]
    )

groq = build_agent()
# groq.print_response("what do you know about US Iran 2026 war?")
groq.print_response("Is it safe to travel there?")