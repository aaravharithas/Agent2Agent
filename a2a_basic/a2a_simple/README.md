# A2A Demo: Greeting Agent

This is a **simple demonstration project** that shows how to create and run an **A2A (Agent-to-Agent) server** using the **Google ADK**. The project implements a **Greeting Agent** that responds to messages with a friendly greeting.

Even if you are new to A2A or Google ADK, this project is designed to be easy to follow.

---

## Table of Contents

1. [What is A2A?](#what-is-a2a)
2. [Project Structure](#project-structure)
3. [How It Works](#how-it-works)
4. [Setup and Installation](#setup-and-installation)
5. [Running the Project](#running-the-project)
6. [Understanding the Code](#understanding-the-code)
7. [Next Steps](#next-steps)

---

## What is A2A?

**A2A** stands for **Agent-to-Agent**. It is a framework that allows agents (software programs) to communicate with each other or with clients.

Key concepts:

* **Agent**: A program that can perform tasks or respond to messages.
* **Skill**: A capability of the agent (e.g., "Greet", "Translate").
* **AgentCard**: Metadata describing the agent (its skills, capabilities, and endpoint).
* **Executor**: The code that handles incoming messages and generates responses.

In this project, the **Greeting Agent** has a single skill: **Greet**, which responds with a friendly message.

---

## Project Structure

```
a2a_demo/
├── __main__.py          # Launches the A2A server
├── agent_executor.py    # Handles incoming messages and generates responses
├── test_client.py       # Acts as a client to test the agent
├── pyproject.toml       # Project dependencies and settings
├── README.md            # This file
```

---

## How It Works

1. The **server** (`__main__.py`) starts an A2A agent using **Uvicorn** (a web server).
2. The server exposes an **AgentCard** at `/.well-known/agent.json` that describes the agent.
3. The **executor** (`agent_executor.py`) contains the logic of the agent.

   * In this case, it simply returns `"Hello from your A2A Agent! 👋"`.
4. The **client** (`test_client.py`) fetches the AgentCard and sends a message to the agent.
5. The agent responds via the **EventQueue**, and the client prints the response.

---

## Setup and Installation

1. **Clone the repository**:

```bash
git clone <repository_url>
cd a2a_demo
```

2. **Create a Python virtual environment** (optional but recommended):

```bash
python -m venv .venv
```

3. **Activate the virtual environment**:

* **Windows**:

```bash
.venv\Scripts\activate
```

* **Mac/Linux**:

```bash
source .venv/bin/activate
```

4. **Install dependencies**:

```bash
pip install --upgrade pip
pip install .
```

> The dependencies include `a2a-sdk`, `google-adk`, `httpx`, and `uvicorn`.

---

## Running the Project

### 1. Start the A2A Server

```bash
uv run .
```

* This starts the server on `http://localhost:9999/`.
* The AgentCard will be available at `http://localhost:9999/.well-known/agent.json`.

### 2. Run the Test Client

```bash
uv run test_client.py
```

* This will send a message to the agent and print the response.
* Expected response:

```json
{
  "result": {
    "events": [
      {
        "type": "message",
        "role": "assistant",
        "text": "Hello from your A2A Agent! 👋"
      }
    ]
  }
}
```

---

## Understanding the Code

### `__main__.py`

* Defines the **AgentCard** and skills.
* Sets up the **request handler** to connect incoming messages to the executor.
* Runs the server using **Uvicorn**.

### `agent_executor.py`

* Contains the **executor** that processes incoming messages.
* Uses **EventQueue** to send messages back to the client.
* Minimal example: simply returns a greeting string.

### `test_client.py`

* Acts as a **client** to interact with the agent.
* Fetches the agent card.
* Sends a message.
* Prints the response.

---

## Next Steps

Once you are comfortable with this basic example, you can:

1. Add more **skills** to your agent.
2. Make the agent **dynamic** by calling APIs or performing calculations.
3. Explore **streaming responses** with the A2A SDK.
4. Integrate with **other agents** using A2A for multi-agent workflows.

---

## References

* [A2A SDK Documentation](https://developers.google.com/adk)
* [Google ADK GitHub](https://github.com/google/a2a-sdk)
* [Uvicorn Documentation](https://www.uvicorn.org/)

---

This README is written for **beginners** so you can follow along even if you have never used A2A or Google ADK before.

---

If you want, I can also create a **diagram showing the flow of messages between client → server → executor → client**, which makes it visually easier to understand how A2A works.

Do you want me to create that diagram?
