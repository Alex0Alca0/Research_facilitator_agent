import asyncio
import sys
import os
from pathlib import Path
from typing import List
from loguru import logger
from dotenv import load_dotenv

# Add mvp to path
sys.path.insert(0, str(Path(__file__).parent))

# Load environment variables immediately
load_dotenv()

# Import ADK components
from google.adk.runners import InMemoryRunner
from google.adk.agents.llm_agent import Agent
from google.adk.agents.base_agent import BaseAgent

# Import tools
from tools.adk_wrappers import (
    fetch_and_parse_paper,
    analyze_paper,
    save_processed_data,
    save_frontend_code,
)


async def run_research_agent(paper_url_or_id: str):
    """
    Runs the Research Facilitator Agent Team using Google ADK.
    """
    logger.info("Initializing Agents...")

    # Models
    summary_model = os.getenv("SUMMARIZATION_MODEL", "gemini-2.5-flash")
    frontend_model = os.getenv("FRONTEND_MODEL", "gemini-2.5")

    # 1. Define Specialist Agents

    # Researcher: Fetches the paper
    researcher = Agent(
        name="Researcher",
        model=summary_model,
        description="Fetches and parses research papers from ArXiv.",
        instruction=(
            "You are a Researcher. Your goal is to fetch the paper using `fetch_and_parse_paper`. "
            "When asked, fetch the paper and return the paper ID and the full text path or content. "
            "If successful, report the Paper ID and Title."
        ),
        tools=[fetch_and_parse_paper],
    )

    # Analyst: Processes the text
    analyst = Agent(
        name="Analyst",
        model=summary_model,
        description="Analyzes paper text, chunks it, and summarizes it.",
        instruction=(
            "You are an Analyst. Your goal is to process the paper text. "
            "You will receive the paper ID (or you can ask for it). "
            "Use `analyze_paper(paper_id)` to generate chunks and summaries. "
            "Then use `save_processed_data` to save the results. "
            "Return the list of chunks (with summaries) and the path where data was saved."
        ),
        tools=[analyze_paper, save_processed_data],
    )

    # Developer: Builds the Frontend
    developer = Agent(
        name="Developer",
        model=frontend_model,
        description="Generates React frontend code.",
        instruction=(
            "You are a Senior React Developer. Your goal is to create a visualization for the paper. "
            "You will receive the paper metadata and a list of processed chunks (titles, summaries, etc.). "
            "You MUST generate a modern, responsive React application using Tailwind CSS. "
            "You MUST add graphics and interactive components for more visual understanding"
            "You as a Front end Devloper will read the chunks and make some interactive graphics about the information"
            "1. Create an `App.jsx` that displays the paper details and lists the chunks as expandable cards. "
            "2. Create a `PaperCard.jsx` component for the individual chunks. "
            "3. Use the `save_frontend_code` tool to save your work. "
            "   - Pass the `App.jsx` code as `app_code`. "
            "   - Pass a dictionary `{'PaperCard.jsx': '...code...'}` as `components`. "
            "Confirm when the code is saved and provide the path."
        ),
        tools=[save_frontend_code],
    )

    # 2. Define Root Agent (Facilitator)
    facilitator = Agent(
        name="Facilitator",
        model=summary_model,
        description="Manages the research process.",
        instruction=(
            "You are the Research Facilitator. You manage a team of agents: Researcher, Analyst, and Developer. "
            "Your goal is to take a user's request (a paper URL) and produce a full frontend visualization. "
            "Follow this plan: "
            "1. Ask the Researcher to fetch the paper. "
            "2. Pass the paper ID and text (from the Researcher) to the Analyst to process it. "
            "3. Pass the processed chunks and paper metadata to the Developer to generate the code. "
            "4. Once the Developer finishes, report the final location of the frontend. "
            "Coordinate the data flow carefully. Ensure the Analyst gets the text and the Developer gets the chunks."
        ),
        sub_agents=[researcher, analyst, developer],
    )

    # 3. Run the Team
    runner = InMemoryRunner(agent=facilitator)

    print(f"\n🚀 Starting Research Facilitator for: {paper_url_or_id}\n")

    # We use run_debug for this MVP script as it simplifies the event loop handling
    # In a production app, we would use run_async directly with session management

    await runner.run_debug(
        user_messages=[
            f"Please process this paper: {paper_url_or_id}",
            "The paper is fetched. Now please ask the Analyst to process the paper text.",
            "The text is processed. Now please ask the Developer to generate the frontend code.",
        ],
        verbose=True,  # Show tool calls
    )


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python mvp/main.py <paper_url_or_id>")
        sys.exit(1)

    paper_target = sys.argv[1]
    asyncio.run(run_research_agent(paper_target))
