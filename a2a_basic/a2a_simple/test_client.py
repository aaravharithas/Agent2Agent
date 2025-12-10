"""
This file is a simple A2A client that communicates with your Greeting Agent.

It demonstrates:
1. Fetching the agent card from the server.
2. Creating an A2A client to interact with the agent.
3. Sending a message to the agent.
4. Receiving and printing the agent's response.

Beginner-friendly explanation included.
"""

# ------------------ Import necessary modules ------------------

import uuid  # Used to generate unique message IDs
import httpx  # Async HTTP client to make requests

# A2A client utilities
from a2a.client import A2ACardResolver, A2AClient

# Data types from the A2A SDK
from a2a.types import (
    AgentCard,          # Represents the agent's metadata
    Message,            # Represents a message to send
    MessageSendParams,  # Wrapper for message parameters
    Part,               # Message part wrapper
    Role,               # Role of message sender (user or assistant)
    SendMessageRequest, # Request object for sending messages
    TextPart,           # Text content of a message
)

# ------------------ Configuration ------------------

# URL where our agent server is running
BASE_URL = "http://localhost:9999"

# Default path for the agent's public card (used by clients to discover the agent)
PUBLIC_AGENT_CARD_PATH = "/.well-known/agent.json"


# ------------------ Main async function ------------------

async def main():
    """
    Runs the client:
    1. Fetch the agent card.
    2. Initialize the A2A client.
    3. Send a greeting message.
    4. Print the response.
    """

    # ---- 1. Create an HTTP client ----
    async with httpx.AsyncClient() as http:

        # ---- 2. Fetch the agent card ----
        # The agent card describes the agent's capabilities and skills.
        resolver = A2ACardResolver(httpx_client=http, base_url=BASE_URL)
        print("Fetching agent card...")
        agent_card: AgentCard = await resolver.get_agent_card()
        print("Fetched agent card:")
        print(agent_card.model_dump_json(indent=2))  # Pretty-print JSON

        # ---- 3. Create the A2A client ----
        # This client will be used to send messages to the agent.
        # Note: A2AClient is currently deprecated; future versions may use ClientFactory.
        client = A2AClient(httpx_client=http, agent_card=agent_card)
        print("A2AClient initialized!")

        # ---- 4. Build a message ----
        # Each message has a unique ID and contains parts (text, images, etc.)
        message = Message(
            role=Role.user,                   # Role of sender: user or assistant
            messageId=str(uuid.uuid4()),       # Unique message ID
            parts=[Part(root=TextPart(text="Hello agent!"))],  # Message content
        )

        # Wrap the message in a SendMessageRequest
        send_request = SendMessageRequest(
            id=str(uuid.uuid4()),              # Unique request ID
            params=MessageSendParams(message=message),
        )

        print("Sending message to agent...")

        # ---- 5. Send the message ----
        response = await client.send_message(send_request)

        # ---- 6. Print the agent's response ----
        # The response contains events, including the agent's message.
        print("Response from agent:")
        print(response.model_dump_json(indent=2))  # Pretty-print JSON


# ------------------ Run the main function ------------------

if __name__ == "__main__":
    # asyncio.run runs the asynchronous main function
    import asyncio
    asyncio.run(main())
