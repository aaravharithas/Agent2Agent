import logging
import os

import uvicorn
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCapabilities, AgentCard, AgentSkill

# Import the Karley ADK agent and executor
from agent import create_agent
from agent_executor import KarleyAgentExecutor

# Environment variables
from dotenv import load_dotenv

# ADK services for session, memory, and artifact handling
from google.adk.artifacts import InMemoryArtifactService
from google.adk.memory.in_memory_memory_service import InMemoryMemoryService
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService

# Load environment variables from a .env file
load_dotenv()

# Set up basic logging configuration
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MissingAPIKeyError(Exception):
    """Custom exception raised when the required API key is missing."""
    pass


def main():
    """
    Main entry point to start the Karley Agent server.

    Responsibilities:
        1. Validates required environment variables (API key or Vertex AI config).
        2. Sets up the agent metadata (capabilities, skills, and agent card).
        3. Creates ADK agent, Runner, and KarleyAgentExecutor.
        4. Sets up the A2A server with request handler and in-memory task store.
        5. Starts the server with Uvicorn.
    """
    host = "localhost"
    port = 10002

    try:
        # -----------------------------
        # Step 1: Validate API key
        # -----------------------------
        # If Vertex AI is not configured, check that GOOGLE_API_KEY exists
        if not os.getenv("GOOGLE_GENAI_USE_VERTEXAI") == "TRUE":
            if not os.getenv("GOOGLE_API_KEY"):
                raise MissingAPIKeyError(
                    "GOOGLE_API_KEY environment variable not set and "
                    "GOOGLE_GENAI_USE_VERTEXAI is not TRUE."
                )

        # -----------------------------
        # Step 2: Define agent capabilities and skills
        # -----------------------------
        capabilities = AgentCapabilities(streaming=True)  # Streaming responses supported

        # Define Karley's skill: checking pickleball schedule
        skill = AgentSkill(
            id="check_schedule",
            name="Check Karley's Schedule",
            description="Checks Karley's availability for a pickleball game on a given date.",
            tags=["scheduling", "calendar"],
            examples=["Is Karley free to play pickleball tomorrow?"],
        )

        # Build the agent card containing metadata for A2A
        agent_card = AgentCard(
            name="Karley Agent",
            description="An agent that manages Karley's schedule for pickleball games.",
            url=f"http://{host}:{port}/",  # The server's base URL
            version="1.0.0",
            defaultInputModes=["text/plain"],
            defaultOutputModes=["text/plain"],
            capabilities=capabilities,
            skills=[skill],
        )

        # -----------------------------
        # Step 3: Create ADK agent and runner
        # -----------------------------
        adk_agent = create_agent()  # Create Karley ADK agent
        runner = Runner(
            app_name=agent_card.name,  # Runner uses the agent's name
            agent=adk_agent,           # ADK agent instance
            artifact_service=InMemoryArtifactService(),  # Store artifacts in memory
            session_service=InMemorySessionService(),    # Session management in memory
            memory_service=InMemoryMemoryService(),      # In-memory memory service
        )

        # Create the executor that bridges A2A requests to the ADK agent
        agent_executor = KarleyAgentExecutor(runner)

        # -----------------------------
        # Step 4: Set up A2A request handler and server
        # -----------------------------
        # Default request handler will handle tasks and pass them to the executor
        request_handler = DefaultRequestHandler(
            agent_executor=agent_executor,
            task_store=InMemoryTaskStore(),  # In-memory task tracking
        )

        # Build the Starlette-based server
        server = A2AStarletteApplication(
            agent_card=agent_card,
            http_handler=request_handler
        )

        # -----------------------------
        # Step 5: Start the Uvicorn server
        # -----------------------------
        uvicorn.run(server.build(), host=host, port=port)

    # -----------------------------
    # Step 6: Error handling
    # -----------------------------
    except MissingAPIKeyError as e:
        logger.error(f"Missing API key error: {e}")
        exit(1)
    except Exception as e:
        logger.error(f"An error occurred during server startup: {e}")
        exit(1)


# Entry point for script execution
if __name__ == "__main__":
    main()
