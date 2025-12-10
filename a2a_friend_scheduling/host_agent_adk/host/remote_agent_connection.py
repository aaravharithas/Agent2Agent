"""
remote_agent_connection.py

This module manages connections to remote A2A agents (friend agents). 
It allows the HostAgent to send messages/tasks to other agents.

Key Concepts:
- Each remote agent has an agent card and URL.
- A2AClient is used to communicate with the remote agent.
- Pending tasks can be tracked (optional for more advanced workflows).
"""

from typing import Callable

import httpx
from a2a.client import A2AClient
from a2a.types import (
    AgentCard,
    SendMessageRequest,
    SendMessageResponse,
    Task,
    TaskArtifactUpdateEvent,
    TaskStatusUpdateEvent,
)
from dotenv import load_dotenv

# Load environment variables from a .env file (if any)
load_dotenv()

# -----------------------------
# Type Aliases for Callbacks
# -----------------------------
# This makes type hints more readable for functions handling task updates
# TaskCallbackArg can be either a Task, TaskStatusUpdateEvent, or TaskArtifactUpdateEvent
TaskCallbackArg = Task | TaskStatusUpdateEvent | TaskArtifactUpdateEvent

# TaskUpdateCallback represents a function signature that takes a task update and an agent card,
# and returns a Task. You can use this for asynchronous callbacks when a task changes.
TaskUpdateCallback = Callable[[TaskCallbackArg, AgentCard], Task]


class RemoteAgentConnections:
    """
    Represents a connection to a single remote agent.

    Attributes:
        agent_client (A2AClient): Client to communicate with the remote agent.
        card (AgentCard): The agent's public card containing metadata.
        conversation_name (str): Optional conversation identifier.
        conversation (Any): Optional object to store conversation state.
        pending_tasks (set): Set of currently pending tasks for tracking.
    """

    def __init__(self, agent_card: AgentCard, agent_url: str):
        """
        Initialize a connection to a remote agent.

        Args:
            agent_card (AgentCard): The public card of the remote agent.
            agent_url (str): The URL where the remote agent is hosted.
        """
        print(f"Initializing RemoteAgentConnections for agent: {agent_card.name}")
        print(f"Agent URL: {agent_url}")

        # HTTP client for asynchronous requests
        self._httpx_client = httpx.AsyncClient(timeout=30)

        # A2AClient allows sending messages to the remote agent using its card
        self.agent_client = A2AClient(
            httpx_client=self._httpx_client,
            agent_card=agent_card,
            url=agent_url
        )

        # Store the agent card for metadata/reference
        self.card = agent_card

        # Optional: store conversation info if needed in future
        self.conversation_name = None
        self.conversation = None

        # Track pending tasks (can be used to check if tasks are complete)
        self.pending_tasks = set()

    def get_agent(self) -> AgentCard:
        """
        Returns the AgentCard of the remote agent.
        Useful for retrieving metadata about the agent.
        """
        return self.card

    async def send_message(
        self, message_request: SendMessageRequest
    ) -> SendMessageResponse:
        """
        Sends a message to the remote agent asynchronously.

        Args:
            message_request (SendMessageRequest): The message to send, including
                                                 the task and context information.

        Returns:
            SendMessageResponse: The response from the remote agent.
        """
        return await self.agent_client.send_message(message_request)
