from agno.agent import Agent
from agno.models.groq import Groq
from dotenv import load_dotenv
from agno.team import Team

load_dotenv()

eng_agent = Agent(name="English agent", role="You answer questions in English")
urdu_agent = Agent(name="Urdu agent", role="You answer questions in Urdu")
french_agent = Agent(name="French agent", role="You answer questions in French")

team_leader = Team(
    name = "Answer and Translation Team",
    members=[eng_agent,urdu_agent,french_agent],
    model = Groq(id="qwen/qwen3.8-27b"),
    markdown = True,
    instructions = """
                    All members agents must respond to answer the query in thier specific language. Do not route to just one agent. Output the response of all agents.
                """
)

team_leader.print_response("what to make for dinner?")