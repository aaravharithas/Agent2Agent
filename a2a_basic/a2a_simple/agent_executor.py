"""
This file defines the "executor" for your A2A agent.

Key concepts for beginners:
1. Executor: The component that processes incoming messages and generates responses.
2. EventQueue: Used to send messages/events back to the client.
3. GreetingAgent: Minimal agent logic that simply returns a greeting string.
"""

# ------------------ Imports ------------------

from pydantic import BaseModel  # Base class for data models
from a2a.server.agent_execution import AgentExecutor  # Base class for executors
from a2a.server.agent_execution.context import RequestContext  # Context of incoming request
from a2a.server.events.event_queue import EventQueue  # Queue to send events back to clients
from a2a.utils import new_agent_text_message  # Utility to create text messages for events


# ------------------ Minimal Agent Logic ------------------

class GreetingAgent(BaseModel):
    """
    Minimal agent that returns a greeting string.

    In a real agent, this class could:
    - Call APIs
    - Run business logic
    - Generate dynamic responses
    """

    async def invoke(self) -> str:
        """
        Return the agent's response as a string.
        Using 'async' to allow asynchronous operations in future.
        """
        return "Hello from your A2A Agent! 👋"


# ------------------ Executor ------------------

class GreetingAgentExecutor(AgentExecutor):
    """
    Executor class that the A2A server calls when a message is received.

    Responsibilities:
    1. Execute the agent logic (GreetingAgent) on incoming messages.
    2. Send responses back to the client using EventQueue.
    """

    def __init__(self):
        # Initialize the agent logic
        self.agent = GreetingAgent()

    async def execute(self, context: RequestContext, event_queue: EventQueue):
        """
        Called automatically by the A2A server when a message arrives.

        Parameters:
        - context: Information about the request (sender, message ID, etc.)
        - event_queue: Used to send responses/events back to the client
        """

        # Call the agent to get the greeting response
        greeting = await self.agent.invoke()

        # Send the greeting back to the client via the event queue
        # Note: Must use 'await' because enqueue_event is asynchronous
        await event_queue.enqueue_event(
            new_agent_text_message(greeting)
        )

    async def cancel(self, context: RequestContext, event_queue: EventQueue):
        """
        Called if a task needs to be cancelled. Not implemented in this simple example.

        In more complex agents, you could:
        - Stop long-running tasks
        - Clean up resources
        """
        raise NotImplementedError("Cancel not supported yet")
