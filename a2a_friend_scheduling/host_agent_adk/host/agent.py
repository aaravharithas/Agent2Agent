"""
agent.py

This file defines the HostAgent, which orchestrates scheduling pickleball games
with friend agents. 

It demonstrates:
1. How to create a Google ADK agent.
2. How to communicate with other agents using A2A.
3. How to define tools that the agent can call.
4. How to manage sessions, memory, and asynchronous streaming of responses.

Terminology for beginners:
- **HostAgent**: The main agent in your project that coordinates tasks.
- **Friend agents**: Other agents (peers) that HostAgent communicates with via A2A.
- **Tool**: A function exposed to the agent that it can call to perform tasks.
- **Runner**: Component of Google ADK that handles execution, memory, and sessions.
"""

import asyncio
import json
import uuid
from datetime import datetime
from typing import Any, AsyncIterable, List

import httpx  # For HTTP requests to other agents
import nest_asyncio  # Allows nested asyncio loops (useful in notebooks or scripts)
from a2a.client import A2ACardResolver  # Resolve remote agent cards
from a2a.types import (
    AgentCard,
    MessageSendParams,
    SendMessageRequest,
    SendMessageResponse,
    SendMessageSuccessResponse,
    Task,
)
from dotenv import load_dotenv  # Load environment variables from .env file
from google.adk import Agent  # Core Google ADK agent
from google.adk.agents.readonly_context import ReadonlyContext
from google.adk.artifacts import InMemoryArtifactService
from google.adk.memory.in_memory_memory_service import InMemoryMemoryService
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.tools.tool_context import ToolContext
from google.genai import types  # Content and message parts

# Local modules that define tools and remote agent connections
from .pickleball_tools import book_pickleball_court, list_court_availabilities
from .remote_agent_connection import RemoteAgentConnections

# Load environment variables (like API keys) from .env
load_dotenv()

# Allow nested event loops to run async code in environments with an existing loop
nest_asyncio.apply()


class HostAgent:
    """
    The HostAgent class is responsible for orchestrating tasks and communicating 
    with other agents. 

    Key Responsibilities:
    - Manage connections to remote agents.
    - Define tools that the agent can call.
    - Handle sending messages to remote agents.
    - Stream agent responses asynchronously.
    """

    def __init__(self):
        # Dictionary of connected remote agents (key: agent name, value: RemoteAgentConnections)
        self.remote_agent_connections: dict[str, RemoteAgentConnections] = {}

        # Store fetched AgentCards (metadata about each agent)
        self.cards: dict[str, AgentCard] = {}

        # Concatenated info about all connected agents (for instruction context)
        self.agents: str = ""

        # Create the Google ADK agent with instructions and tools
        self._agent = self.create_agent()

        # Unique ID for the host agent, used in session management
        self._user_id = "host_agent"

        # Runner manages agent execution, sessions, memory, and artifact storage
        self._runner = Runner(
            app_name=self._agent.name,
            agent=self._agent,
            artifact_service=InMemoryArtifactService(),  # Stores outputs temporarily
            session_service=InMemorySessionService(),    # Stores session state
            memory_service=InMemoryMemoryService(),      # Stores agent memory
        )

    async def _async_init_components(self, remote_agent_addresses: List[str]):
        """
        Initializes connections to remote friend agents via A2A.
        
        Steps:
        1. For each remote agent URL, fetch its agent card (metadata about capabilities and skills).
        2. Store the connection in self.remote_agent_connections.
        3. Store the agent card in self.cards for easy reference.
        4. If the agent cannot be reached, print an error and skip.
        """
        async with httpx.AsyncClient(timeout=30) as client:
            for address in remote_agent_addresses:
                # Create a resolver to fetch the agent card from the remote agent
                card_resolver = A2ACardResolver(client, address)
                try:
                    card = await card_resolver.get_agent_card()  # Fetch metadata
                    remote_connection = RemoteAgentConnections(
                        agent_card=card, agent_url=address
                    )
                    self.remote_agent_connections[card.name] = remote_connection
                    self.cards[card.name] = card
                except httpx.ConnectError as e:
                    print(f"ERROR: Failed to get agent card from {address}: {e}")
                except Exception as e:
                    print(f"ERROR: Failed to initialize connection for {address}: {e}")

        # Prepare a human-readable summary of available friend agents
        agent_info = [
            json.dumps({"name": card.name, "description": card.description})
            for card in self.cards.values()
        ]
        self.agents = "\n".join(agent_info) if agent_info else "No friends found"
        print("agent_info:", agent_info)

    @classmethod
    async def create(cls, remote_agent_addresses: List[str]):
        """
        Factory method to create and initialize a HostAgent asynchronously.
        This is recommended to handle async initialization of remote agents.
        """
        instance = cls()
        await instance._async_init_components(remote_agent_addresses)
        return instance

    def create_agent(self) -> Agent:
        """
        Creates the Google ADK agent and defines its:
        - model
        - name
        - instruction (root_instruction)
        - description
        - tools that can be called (send_message, book_pickleball_court, list_court_availabilities)
        """
        return Agent(
            model="gemini-2.5-flash",  # Google Gemini LLM
            name="Host_Agent",
            instruction=self.root_instruction,
            description="This Host agent orchestrates scheduling pickleball with friends.",
            tools=[
                self.send_message,
                book_pickleball_court,
                list_court_availabilities,
            ],
        )

    def root_instruction(self, context: ReadonlyContext) -> str:
        """
        Returns the “brain” instructions for the agent.
        This string tells the agent:
        - Its role
        - Its responsibilities
        - How to interact with friend agents
        - The current date (important for scheduling tasks)
        """
        return f"""
        **Role:** You are the Host Agent, an expert scheduler for pickleball games.
        Your primary function is to coordinate with friend agents to find a suitable time
        to play and then book a court.

        **Core Directives:**
        - Initiate planning when asked to schedule a game.
        - Ask each friend agent for their availability using `send_message`.
        - Analyze responses and find common timeslots.
        - Check court availability with `list_court_availabilities`.
        - Propose times to user and book court with `book_pickleball_court`.
        - Communicate clearly and concisely.
        - Use only available tools; do not assume information.
        - Each available agent represents a friend.

        **Today's Date (YYYY-MM-DD):** {datetime.now().strftime("%Y-%m-%d")}

        <Available Agents>
        {self.agents}
        </Available Agents>
        """

    async def stream(self, query: str, session_id: str) -> AsyncIterable[dict[str, Any]]:
        """
        Streams responses asynchronously. This is useful when agent reasoning takes time.
        Yields partial updates until final response is ready.

        Parameters:
        - query: user message or task
        - session_id: unique session identifier
        """
        # Get or create session for this user
        session = await self._runner.session_service.get_session(
            app_name=self._agent.name,
            user_id=self._user_id,
            session_id=session_id,
        )
        content = types.Content(role="user", parts=[types.Part.from_text(text=query)])
        if session is None:
            session = await self._runner.session_service.create_session(
                app_name=self._agent.name,
                user_id=self._user_id,
                state={},
                session_id=session_id,
            )

        # Run the agent asynchronously
        async for event in self._runner.run_async(
            user_id=self._user_id, session_id=session.id, new_message=content
        ):
            if event.is_final_response():
                # Once final response is available, collect text
                response = ""
                if event.content and event.content.parts and event.content.parts[0].text:
                    response = "\n".join([p.text for p in event.content.parts if p.text])
                yield {"is_task_complete": True, "content": response}
            else:
                # Yield interim updates while agent is still reasoning
                yield {"is_task_complete": False, "updates": "The host agent is thinking..."}

    async def send_message(self, agent_name: str, task: str, tool_context: ToolContext):
        """
        Sends a task or message to a remote agent using A2A.
        Handles creating unique IDs for message, task, and context.

        Returns:
        - List of response parts from remote agent
        """
        if agent_name not in self.remote_agent_connections:
            raise ValueError(f"Agent {agent_name} not found")
        client = self.remote_agent_connections[agent_name]

        # Generate unique IDs for task management
        state = tool_context.state
        task_id = state.get("task_id", str(uuid.uuid4()))
        context_id = state.get("context_id", str(uuid.uuid4()))
        message_id = str(uuid.uuid4())

        # Build the message payload
        payload = {
            "message": {
                "role": "user",
                "parts": [{"type": "text", "text": task}],
                "messageId": message_id,
                "taskId": task_id,
                "contextId": context_id,
            },
        }

        message_request = SendMessageRequest(
            id=message_id, params=MessageSendParams.model_validate(payload)
        )
        send_response: SendMessageResponse = await client.send_message(message_request)

        # Validate response
        if not isinstance(send_response.root, SendMessageSuccessResponse) or not isinstance(send_response.root.result, Task):
            print("Received a non-success or non-task response. Cannot proceed.")
            return

        # Extract text content from response artifacts
        response_content = send_response.root.model_dump_json(exclude_none=True)
        json_content = json.loads(response_content)
        resp = []
        if json_content.get("result", {}).get("artifacts"):
            for artifact in json_content["result"]["artifacts"]:
                if artifact.get("parts"):
                    resp.extend(artifact["parts"])
        return resp


def _get_initialized_host_agent_sync():
    """
    Helper function to create and initialize the HostAgent synchronously.
    Handles async execution under the hood.
    """
    async def _async_main():
        # URLs of friend agents to connect
        friend_agent_urls = ["http://localhost:10002"]
        print("initializing host agent")
        hosting_agent_instance = await HostAgent.create(remote_agent_addresses=friend_agent_urls)
        print("HostAgent initialized")
        return hosting_agent_instance.create_agent()

    try:
        return asyncio.run(_async_main())
    except RuntimeError as e:
        # Handles case where asyncio loop is already running (e.g., Jupyter)
        if "asyncio.run() cannot be called from a running event loop" in str(e):
            print(
                "Warning: Event loop already running. Initialize HostAgent within async function."
            )
        else:
            raise


# Create and initialize the root agent
root_agent = _get_initialized_host_agent_sync()
