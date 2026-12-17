from agno.agent import Agent
from agno.models.openai import OpenAIResponses
from agno.models.groq import Groq
from dotenv import load_dotenv
from agno.tools.duckduckgo import DuckDuckGoTools
from agno.tools.yfinance import YFinanceTools

load_dotenv()

def build_agent():
    return Agent(
        model=Groq(id="qwen/qwen3.8-27b", max_tokens=800),
        description="You are investment analyst that researches stock prices, analyst recommendations, and stock fundamentals!",
        markdown=True,                 # Format responses in markdown
        tools = [YFinanceTools(),DuckDuckGoTools()],
        instructions=["Format your response using markdown and use tables to display data where possible.Use given tools whenever possible!"],
        add_datetime_to_context=True
    )

groq = build_agent()
groq.print_response("What is the current stock price of NVIDIA?")