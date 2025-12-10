"""
This file launches a simple A2A server using the A2A SDK.
It demonstrates a minimal agent that responds to messages with a greeting.

A beginner-friendly explanation:

1. Define a skill that the agent can perform (e.g., "Greet").
2. Create an AgentCard which describes the agent to clients.
3. Set up a RequestHandler that connects messages to your executor logic.
4. Build the Starlette-based A2A server application.
5. Run the server using Uvicorn.
"""

# ------------------ Import necessary modules ------------------

# Uvicorn is an ASGI server used to run the Starlette application
import uvicorn

# Starlette app class from A2A SDK
from a2a.server.apps import A2AStarletteApplication

# DefaultRequestHandler connects incoming HTTP/JSON-RPC messages to your executor
from a2a.server.request_handlers import DefaultRequestHandler

# In-memory store for tasks (no persistence needed for this simple demo)
from a2a.server.tasks import InMemoryTaskStore

# Data types used to describe the agent and its capabilities
from a2a.types import AgentCapabilities, AgentCard, AgentSkill

# Import the executor that contains the logic to respond to messages
from agent_executor import GreetingAgentExecutor


# ------------------ Main function ------------------
def main():
    """
    Sets up and runs the A2A server.
    """

    # ---- 1. Define the agent's skill ----
    # Each skill describes a single capability of your agent.
    skill = AgentSkill(
        id="hello_world",                       # Unique identifier for the skill
        name="Greet",                            # Human-readable name
        description="Returns a friendly greeting",  # What the skill does
        tags=["greeting", "hello", "world"],     # Keywords for search/discovery
        examples=["Hello", "Hey there", "Hi!"],  # Example inputs that trigger this skill
    )

    # ---- 2. Create the AgentCard ----
    # The AgentCard is a JSON object describing your agent, served at /.well-known/agent.json
    # Clients fetch this to know how to communicate with your agent.
    agent_card = AgentCard(
        name="Greeting Agent",                  # Agent display name
        description="A simple agent that returns a greeting",  # Short description
        url="http://localhost:9999/",           # URL where this agent is hosted
        defaultInputModes=["text"],             # Input types supported
        defaultOutputModes=["text"],            # Output types supported
        skills=[skill],                          # List of skills this agent can perform
        version="1.0.0",                         # Agent version
        capabilities=AgentCapabilities(),       # Optional capabilities (left default here)
    )

    # ---- 3. Set up the request handler ----
    # The DefaultRequestHandler connects incoming messages to the executor.
    # The executor contains the actual logic for generating responses.
    request_handler = DefaultRequestHandler(
        agent_executor=GreetingAgentExecutor(),  # Our custom executor for greetings
        task_store=InMemoryTaskStore(),          # Stores ongoing tasks in memory
    )

    # ---- 4. Build the A2A Starlette application ----
    # This wraps the handler and AgentCard into a web server app.
    app = A2AStarletteApplication(
        http_handler=request_handler,  # Connects HTTP requests to our executor
        agent_card=agent_card,         # Provides agent info to clients
    )

    # ---- 5. Start the server ----
    # Run the server on all interfaces (0.0.0.0) and port 9999
    # Clients can now send messages to this agent at http://localhost:9999/
    uvicorn.run(app.build(), host="0.0.0.0", port=9999)


# ------------------ Run main function ------------------
if __name__ == "__main__":
    # This ensures the server only starts when this file is run directly
    main()
