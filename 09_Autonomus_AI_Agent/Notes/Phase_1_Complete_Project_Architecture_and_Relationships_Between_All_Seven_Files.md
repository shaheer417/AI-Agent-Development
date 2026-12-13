# Phase 1 — Understanding the Complete Project Architecture and Relationships Between All Seven Files

We will begin our **Stateful MCP-Based Agentic AI Loop** learning journey according to your uploaded Markdown teaching plan.

As agreed, we will not repeat the detailed Python explanations of `state.py`, `mcp_client.py`, and `server.py`. You already understand these files. Our objective in Phase 1 is to understand how these three files connect with `executor.py`, `planner.py`, `loop.py`, and `runner.py`.

We will gradually move from understanding individual Python functions to understanding how an entire Agentic AI execution engine works.

## 1. Learning roadmap

| Phase | Topic | Description |
|---:|---|---|
| 1 | Complete project architecture | Current lesson — Current phase |
| 2 | executor.py | Tool execution and result extraction |
| 3 | planner.py | LLM-based decision-making |
| 4 | loop.py | Agent execution engine — highest priority |
| 5 | runner.py | Application orchestration |
| 6 | Complete end-to-end execution | All seven files working together |
| 7 | Relationship with LangGraph | From core Python to frameworks |
| 8 | Python and Agentic AI practice exercises | Jupyter Notebook exercises |
| 9 | Limitations and future improvements | Production readiness |

We are following the nine phases defined in your uploaded teaching plan, with particular attention to `loop.py`, `planner.py`, and `runner.py`. (Source: uploaded teaching plan, lines 77–107.)

---

## 2. Understanding what we are actually building

Your project is a **stateful, multi-step, MCP-based AI agent** that uses an LLM to decide which tool should be executed next.

There are four important characteristics of this project.

| Characteristic | Meaning | Implementation |
|---|---|---|
| Stateful | Remembers previous actions and observations | `state.py` |
| Multi-step | Can perform multiple execution iterations | `loop.py` |
| Agentic | Uses an LLM to decide the next action | `planner.py` |
| MCP-based | Discovers and executes external tools through MCP | `mcp_client.py`, `server.py` |

Unlike a simple chatbot that receives a question and generates a response, your agent can perform multiple operations before generating its final response.

### Traditional LLM application

```text
User Request
      │
      ▼
     LLM
      │
      ▼
Final Answer
```

### Your Agentic AI application

```text
User Request
      │
      ▼
Initialize State
      │
      ▼
LLM Planner ◄────────────────┐
      │                      │
      ▼                      │
Select Tool                  │
      │                      │
      ▼                      │
Execute MCP Tool             │
      │                      │
      ▼                      │
Receive Observation          │
      │                      │
      ▼                      │
Update State                 │
      │                      │
      ▼                      │
More work required? ── Yes ──┘
      │
      No
      │
      ▼
Generate Final Answer
```

The most important difference is that your agent can use the results of previous actions to decide what it should do next.

This is the foundation of **observation-based decision-making in Agentic AI**.

---

## 3. Complete project folder structure

Your project consists of the following seven Python files.

```text
Agentic_AI_Loop/
│
├── server.py
├── mcp_client.py
├── state.py
├── planner.py
├── executor.py
├── loop.py
└── runner.py
```

### Responsibilities of all seven files

| File | Primary responsibility | Mental model |
|---|---|---|
| `server.py` | Defines and exposes MCP tools | Toolbox |
| `mcp_client.py` | Communicates with the MCP server | Communication bridge |
| `state.py` | Maintains execution information | Working memory |
| `planner.py` | Decides the next action | Brain |
| `executor.py` | Executes actions and extracts results | Hands |
| `loop.py` | Controls repeated execution | Heart |
| `runner.py` | Connects and starts all components | Central coordinator |

### Complete architecture diagram

```text
                         User Request
                              │
                              ▼
                          runner.py
             Application orchestration and initialization
                              │
                              ▼
                           loop.py
                 Central agent execution engine
                              │
           ┌──────────────────┼──────────────────┐
           ↕                  ↕                  ↕
       planner.py          state.py          executor.py
      Decision-making    Working memory     Tool execution
           ↕                                     ↕
         LLM API                            mcp_client.py
                                                 ↕
                                              server.py
                                                 │
                                   Tools exposed by server.py
                                   ├── current_time
                                   ├── roll_dice
                                   └── generate_password
```

The important point is that each file has a separate responsibility, but all seven files cooperate to implement a complete agent execution lifecycle.

This architectural approach is known as **separation of concerns**.

---

## 4. Understanding the relationship of `server.py` with the other files

As agreed, we will not repeat the complete line-by-line explanation of `server.py`.

We will only understand its architectural responsibility.

Your `server.py` exposes three MCP tools.

| Tool name | Responsibility | Return value |
|---|---|---|
| `current_time()` | Retrieves the current date and time | String |
| `roll_dice()` | Generates a random integer between 1 and 6 | Integer |
| `generate_password()` | Generates a password using secure randomness | String |

(Source: `server.py`, lines 1–52.)

### What is the responsibility of `server.py`?

The server provides capabilities that the AI agent can use.

For example, the LLM does not need to guess the current time. It can select the `current_time` tool and obtain information from the MCP server.

Similarly, the agent can request password generation or dice rolling.

### How does `server.py` connect with the other files?

```text
server.py
    │
    │ Exposes tools
    ▼
mcp_client.py
    │
    │ Discovers available tools
    ▼
runner.py
    │
    │ Passes available tools
    ▼
loop.py
    │
    │ Provides tools to planner
    ▼
planner.py
    │
    │ Selects a tool
    ▼
executor.py
    │
    ▼
mcp_client.py
    │
    │ Sends tool execution request
    ▼
server.py
```

Notice that the planner does not directly execute any function inside `server.py`.

Instead, the planner receives information about the available tools and decides which tool should be executed.

The executor and MCP client are responsible for executing the selected tool.

### Important Agentic AI distinction

| Responsibility | Component |
|---|---|
| Decide what should be done | LLM planner |
| Provide available capabilities | MCP server |
| Communicate with external tools | MCP client |
| Execute selected action | Executor |
| Control execution sequence | Agent loop |

This separation makes the architecture modular.

### Relationship with LangGraph

In a LangGraph-based application, tools can also be provided by an external MCP server.

Conceptually:

```text
LangGraph Agent Node
          │
          ▼
     Tool Execution
          │
          ▼
      MCP Client
          │
          ▼
      MCP Server
```

You are already learning how an external tool provider connects with an agent framework, without implementing LangGraph itself yet.

---

## 5. Understanding the relationship of `mcp_client.py` with the other files

Your `mcp_client.py` contains four important functions.

| Function | Responsibility | Called from |
|---|---|---|
| `connect()` | Establishes MCP connection | `runner.py` |
| `disconnect()` | Closes MCP connection | `runner.py` |
| `discover_tools()` | Retrieves available tools | `runner.py` |
| `execute_tool()` | Executes a specific tool | `executor.py` |

(Source: `mcp_client.py`, lines 4–65.)

We will understand these functions from the perspective of their relationships rather than studying their Python syntax again.

### Relationship 1 — `runner.py` and `mcp_client.py`

Your `runner.py` imports the following functions.

```python
from mcp_client import (
    connect,
    disconnect,
    discover_tools
)
```

Inside `main()`:

```python
client = await connect()

tools = await discover_tools(client)
```

The first function establishes a connection.

The second function uses that connection to discover the available tools.

### What information is returned?

Conceptually, the available tools might look like the following:

```python
[
    {
        "name": "current_time",
        "description": "Return the current date and time."
    },
    {
        "name": "roll_dice",
        "description": "Roll a six-sided dice."
    },
    {
        "name": "generate_password",
        "description": "Generate a secure password."
    }
]
```

This dictionary-based representation is simplified for learning purposes. Your actual MCP client returns tool objects with attributes and additional metadata.

This distinction will become particularly important when we study `planner.py`.

For example:

```python
tool.name

tool.description
```

These expressions access attributes of the discovered tool objects.

### Relationship 2 — `executor.py` and `mcp_client.py`

Your `executor.py` imports:

```python
from mcp_client import execute_tool
```

Then:

```python
result = await execute_tool(
    client,
    action
)
```

Suppose the planner selects:

```python
action = "roll_dice"
```

The executor effectively calls:

```python
result = await execute_tool(
    client,
    "roll_dice"
)
```

The MCP client sends the tool execution request to the server.

The server executes the corresponding function and returns its result.

### Complete communication process

```text
executor.py
    action = "roll_dice"
          │
          │ execute_tool(client, action)
          ▼
mcp_client.py
    Send MCP tool call
          │
          ▼
server.py
    roll_dice()
    4
    Example tool result
          │
          ▼
mcp_client.py
    Returns structured tool result
          │
          ▼
executor.py
    Extracts the text from the returned result
          │
          ▼
loop.py
    Receives the observation
```

### Why do we need both `mcp_client.py` and `executor.py`?

This is an important architectural question.

| MCP client | Executor |
|---|---|
| Handles MCP communication | Handles agent-level action execution |
| Sends tool requests | Receives the selected action |
| Returns tool result objects | Extracts useful information from results |
| Focuses on communication | Focuses on observation preparation |
| Does not decide which tool to use | Does not decide which tool to use |

The MCP client is primarily responsible for communicating with the external tool provider.

The executor is responsible for converting the selected action into an observation that the agent can use.

This separation also makes it possible to modify the result processing logic without modifying the MCP communication logic.

---

## 6. Understanding the relationship of `state.py` with the other files

You have already studied `state.py`, `test_state.py`, and the 12 Python practice exercises.

Now we will understand why those exercises were important for this project.

Recall the state dictionary.

```python
{
    "user_request": user_request,
    "current_step": 0,
    "max_steps": max_steps,
    "actions": [],
    "observations": [],
    "finished": False,
    "final_answer": ""
}
```

Your state acts as a shared information structure that connects different agent components.

### Which component uses which part of the state?

| State key | Created or updated by | Used by |
|---|---|---|
| `user_request` | `create_state()` | Planner and final answer generator |
| `current_step` | `next_step()` | Execution controller and observation recorder |
| `max_steps` | `create_state()` | Continuation checker |
| `actions` | `add_action()` | Planner and final answer generator |
| `observations` | `record_observation()` | Planner and final answer generator |
| `finished` | `finish()` | Continuation checker |
| `final_answer` | `finish()` | Runner |

### Shared state architecture

```text
planner.py                         loop.py
Reads request, actions             Controls and updates state
and observations
       ▲                                  ↕
       │                                  │
       └──────────────────┬───────────────┘
                          │
              Shared State Dictionary
              ├── user_request   Original task
              ├── current_step   Execution counter
              ├── max_steps      Execution budget
              ├── actions        Action history
              ├── observations   Tool results
              ├── finished       Completion flag
              └── final_answer   Final response
                          ↕
                      runner.py
    format_answer() reads execution information;
    main() receives the final state
```

### Relationship 1 — `state.py` and `loop.py`

Inside `loop.py`:

```python
state = create_state(user_request)
```

This creates the initial agent state.

Then:

```python
while can_continue(state):
```

The agent checks whether execution is allowed.

During each tool execution iteration:

```python
add_action(state, action)
```

```python
record_observation(
    state,
    action,
    observation
)
```

```python
next_step(state)
```

These functions update the same dictionary throughout the execution lifecycle. (Source: `loop.py`, lines 20–61.)

This is exactly the mutable dictionary concept that we practiced earlier.

### Relationship 2 — `state.py` and `planner.py`

Your planner receives the state.

```python
def planner(state, tools):
```

Inside the planner prompt:

```python
User Request:
{state["user_request"]}

Completed Actions:
{state["actions"]}

Previous Observations:
{state["observations"]}
```

The state provides the LLM with information about what has already happened.

Suppose the initial state contains:

```python
"actions": [],
"observations": []
```

The LLM knows that no actions have been recorded.

After executing one tool:

```python
"actions": [
    "roll_dice"
],

"observations": [
    {
        "step": 0,
        "action": "roll_dice",
        "observation": "4"
    }
]
```

The next time the planner is called, it receives the updated information.

This enables the planner to use previous results when selecting the next action.

### Important clarification — Does the LLM automatically remember previous iterations?

Not in your current implementation.

Every planner call creates a new prompt using the current state.

The LLM receives previous actions and observations because your Python application explicitly includes them in the prompt.

```text
First LLM Call
      │
      ▼
Initial State
      │
      ▼
Select Action
      │
      ▼
Execute Action
      │
      ▼
Update State
      │
      ▼
Second LLM Call
      │
      ▼
Updated State included in new prompt
      │
      ▼
Select Next Action
```

**The state dictionary acts as the agent's application-managed working memory.**

This is not the same as permanent memory, a vector database, or conversation persistence.

### Relationship 3 — `state.py` and `runner.py`

Your `runner.py` contains:

```python
def format_answer(state):
```

Inside this function, the original user request, performed actions, and observations are included in a new LLM prompt.

The final answer generator uses this information to prepare a natural-language response.

After the execution loop returns, `runner.py` accesses:

```python
print(state["final_answer"])
```

Therefore, the state connects the beginning of the execution process with the final response.

---

## 7. Understanding `planner.py` in the overall architecture

We will study this file thoroughly in Phase 3.

For now, understand its primary responsibility:

**The planner decides what the agent should do next.**

Its input consists of two things.

```python
def planner(state, tools):
```

| Input | Information |
|---|---|
| `state` | What the user requested and what the agent has already done |
| `tools` | What capabilities are available to the agent |

Its expected output is one of the following strings:

```python
"current_time"
```

```python
"roll_dice"
```

```python
"generate_password"
```

```python
"FINISH"
```

### Planner mental model

```text
User Request
      +
Completed Actions
      +
Previous Observations
      +
Available Tools
      │
      ▼
  LLM Planner
      │
      ▼
Next Action or FINISH
```

### Example

Suppose the user asks:

```text
Roll a dice and tell me the current time.
```

One possible sequence of planner decisions is:

| Planner call | Completed actions | Selected next action |
|---|---|---|
| First | None | `roll_dice` |
| Second | `roll_dice` | `current_time` |
| Third | `roll_dice`, `current_time` | `FINISH` |

The actual order is dynamically determined by the LLM.

The planner does not execute the tools.

It only returns its decision to `loop.py`.

### Agentic AI concept

This is a basic form of **LLM-based dynamic action selection and observation-based replanning**.

The planner is what gives your agent the ability to make decisions rather than simply follow a completely predefined sequence of tool calls.

---

## 8. Understanding `executor.py` in the overall architecture

We will study this file in detail in Phase 2.

Its responsibility is to execute the selected action and return an observation.

```python
async def execute_action(action, client):

    result = await execute_tool(
        client,
        action
    )

    if hasattr(result, "content"):

        if result.content:

            return result.content[0].text

    return str(result)
```

### Input and output

| Input | Example |
|---|---|
| `action` | `"roll_dice"` |
| `client` | Connected MCP client |

| Output | Example |
|---|---|
| Observation | `"4"` |

### Mental diagram

```text
Selected Action
"roll_dice"
      │
      ▼
execute_action()
      │
      ▼
execute_tool()
      │
      ▼
MCP Server
      │
      ▼
Structured Tool Result
      │
      ▼
Extract Useful Content
      │
      ▼
Observation: "4"
```

In the next phase, we will particularly focus on:

```python
if hasattr(result, "content"):

    if result.content:

        return result.content[0].text
```

This will introduce important Python concepts related to objects, attributes, nested conditions, truthiness, and structured API responses.

---

## 9. Understanding `loop.py` — The heart of the AI agent

This is the most important file in our learning project.

We will study it in maximum detail in Phase 4.

For now, understand that `loop.py` coordinates the planner, executor, state management functions, and final answer generator.

### Core execution logic

The following is the main execution logic from your uploaded `loop.py`, with comments and debugging print statements omitted for this architectural overview.

```python
state = create_state(user_request)

while can_continue(state):

    action = planner(state, tools)

    if action == "FINISH":

        answer = format_answer(state)

        finish(state, answer)

        break

    observation = await execute_action(
        action,
        client
    )

    add_action(state, action)

    record_observation(
        state,
        action,
        observation
    )

    next_step(state)

return state
```

### Why is the `while` loop so important?

Imagine that we did not have a `while` loop.

```python
action = planner(state, tools)

observation = await execute_action(
    action,
    client
)
```

The agent would select and execute only one action through this code.

However, the user might require multiple operations.

The `while` loop makes repeated execution possible.

```text
Iteration 1

Plan → Execute → Observe → Update State

Iteration 2

Plan → Execute → Observe → Update State

Iteration 3

Plan → Execute → Observe → Update State

Completion

FINISH → Generate Answer → Return State
```

### The four fundamental stages of your agent loop

```text
STAGE 1
PLAN
planner.py ◄─────────────────────────────────┐
    │                                        │
    ▼                                        │
STAGE 2                                      │
ACT                                          │
executor.py + MCP                            │
    │                                        │
    │ Tool result                            │
    ▼                                        │
STAGE 3                                      │
OBSERVE                                      │
Extract tool result                          │
    │                                        │
    ▼                                        │
STAGE 4                                      │
UPDATE STATE                                 │
    │                                        │
    └── Repeat if execution can continue ────┘
```

*The agent repeats this cycle until the planner selects FINISH or the execution limit is reached.*

This resembles the high-level execution pattern used by ReAct-style agents.

```text
Plan → Act → Observe → Repeat
```

Your implementation is a simplified custom agent loop inspired by that pattern, rather than a complete implementation of the original ReAct methodology.

---

## 10. Understanding `runner.py` — The application coordinator

The `runner.py` file is responsible for bringing all components together.

We will study it thoroughly in Phase 5.

The application starts through:

```python
if __name__ == "__main__":
    asyncio.run(main())
```

The `main()` function establishes the MCP connection, discovers tools, receives the user request, calls the agent execution loop, displays the final answer, and disconnects from the MCP server on the normal execution path.

### Most important code in `runner.py`

```python
state = await run_agent_loop(
    user_request,
    planner,
    execute_action,
    format_answer,
    tools,
    client
)
```

This is one of the most important Python expressions in your entire project.

Notice that three functions are being passed as arguments.

```python
planner
```

```python
execute_action
```

```python
format_answer
```

We are not executing these functions here.

We are passing their references to `run_agent_loop()`.

### Relationship between `runner.py` and `loop.py`

**Inside `runner.py`:**

```python
state = await run_agent_loop(
    user_request,
    planner,
    execute_action,
    format_answer,
    tools,
    client
)
```

**Inside `loop.py`:**

```python
async def run_agent_loop(
    user_request,
    planner,
    execute_action,
    format_answer,
    tools,
    client
):
```

### Parameter and argument mapping

| Argument passed from `runner.py` | Parameter received by `loop.py` | Data type or object |
|---|---|---|
| `user_request` | `user_request` | String |
| `planner` | `planner` | Function |
| `execute_action` | `execute_action` | Async function |
| `format_answer` | `format_answer` | Function |
| `tools` | `tools` | Collection of tool objects |
| `client` | `client` | MCP client object |

### Simple mental diagram

```text
runner.py

    user_request ──────────┐
    planner ───────────────┤
    execute_action ────────┤
    format_answer ─────────┼──► run_agent_loop()
    tools ─────────────────┤          │
    client ────────────────┘          │
                                      ▼
                               Agent Execution
                                      │
                                      ▼
                                Final State
                                      │
                                      ▼
                                  runner.py
```

This design introduces the Python concepts of first-class functions, higher-order functions, and dependency injection.

The benefit is that `loop.py` does not need to hardcode the implementation of the planner or executor. It receives those functions from outside.

For example, during testing, we could pass a simulated planner instead of an actual LLM-based planner.

We will explore this important concept in detail in Phase 5.

---

## 11. Function dependencies between all seven files

Understanding imports and function dependencies is particularly important when working with modular Agentic AI applications.

### Direct import relationships

| File | Imports from project files |
|---|---|
| `runner.py` | `mcp_client.py`, `planner.py`, `executor.py`, `loop.py` |
| `loop.py` | `state.py` |
| `executor.py` | `mcp_client.py` |
| `planner.py` | No direct imports from other project files |
| `state.py` | No direct imports from other project files |
| `mcp_client.py` | No direct imports from other project files |
| `server.py` | No direct imports from other project files |

An important distinction is that a file can use another file's functions indirectly without importing that file itself.

For example, `loop.py` executes the planner function, but it does not directly import:

```python
from planner import planner
```

Instead, the function is passed from `runner.py`.

### Import dependency diagram

```text
runner.py
│
├── imports planner.py
│
├── imports executor.py
│       │
│       └── imports mcp_client.py
│
├── imports loop.py
│       │
│       └── imports state.py
│
└── imports mcp_client.py
        │
        └── Connects to server.py through MCP
```

Notice that connecting to `server.py` through MCP is not the same as importing `server.py` as a Python module.

Your MCP client uses:

```python
client = Client("server.py")
```

This establishes the MCP client configuration for communicating with the server script.

### Runtime function relationships

| Caller | Function called | Defined in |
|---|---|---|
| `main()` | `connect()` | `mcp_client.py` |
| `main()` | `discover_tools()` | `mcp_client.py` |
| `main()` | `run_agent_loop()` | `loop.py` |
| `run_agent_loop()` | `create_state()` | `state.py` |
| `run_agent_loop()` | `can_continue()` | `state.py` |
| `run_agent_loop()` | `planner()` | `planner.py` |
| `run_agent_loop()` | `execute_action()` | `executor.py` |
| `execute_action()` | `execute_tool()` | `mcp_client.py` |
| `run_agent_loop()` | `add_action()` | `state.py` |
| `run_agent_loop()` | `record_observation()` | `state.py` |
| `run_agent_loop()` | `next_step()` | `state.py` |
| `run_agent_loop()` | `format_answer()` | `runner.py` |
| `run_agent_loop()` | `finish()` | `state.py` |
| `main()` | `disconnect()` | `mcp_client.py` |

---

## 12. How information travels between all seven files

Let's briefly simulate a complete execution scenario.

We will perform the detailed end-to-end explanation in Phase 6.

For now, our objective is to understand the relationships between the files.

### User request

```text
Roll a dice and tell me the current time.
```

### Step 1 — Application starts

File: `runner.py`

```python
client = await connect()

tools = await discover_tools(client)
```

The application connects to the MCP server and retrieves information about its tools.

### Step 2 — Initialize state

File: `loop.py`, using `state.py`

```python
state = create_state(user_request)
```

Initial state:

```python
{
    "user_request": "Roll a dice and tell me the current time.",
    "current_step": 0,
    "max_steps": 5,
    "actions": [],
    "observations": [],
    "finished": False,
    "final_answer": ""
}
```

### Step 3 — Planner selects the first action

File: `planner.py`

```python
action = planner(state, tools)
```

Suppose the LLM returns:

```python
"roll_dice"
```

### Step 4 — Executor executes the selected action

Files: `executor.py`, `mcp_client.py`, `server.py`

```python
observation = await execute_action(
    action,
    client
)
```

Suppose the extracted observation is:

```python
"4"
```

### Step 5 — Update state

Files: `loop.py`, `state.py`

```python
add_action(state, action)

record_observation(
    state,
    action,
    observation
)

next_step(state)
```

Updated state:

```python
{
    "user_request": "Roll a dice and tell me the current time.",
    "current_step": 1,
    "max_steps": 5,
    "actions": [
        "roll_dice"
    ],
    "observations": [
        {
            "step": 0,
            "action": "roll_dice",
            "observation": "4"
        }
    ],
    "finished": False,
    "final_answer": ""
}
```

### Step 6 — Planner receives the updated state

The `while` loop executes again.

```python
action = planner(state, tools)
```

This time, the planner can see that the dice-rolling action has already been performed.

Suppose it selects:

```python
"current_time"
```

The executor calls the MCP tool, receives its result, and returns the observation.

For our learning example, assume the returned time is:

```text
13-12-2026 10:35:00
```

This is a simulated result, not a live time retrieval.

### Step 7 — Record the second observation

The state now contains:

```python
{
    "user_request": "Roll a dice and tell me the current time.",
    "current_step": 2,
    "max_steps": 5,
    "actions": [
        "roll_dice",
        "current_time"
    ],
    "observations": [
        {
            "step": 0,
            "action": "roll_dice",
            "observation": "4"
        },
        {
            "step": 1,
            "action": "current_time",
            "observation": "13-12-2026 10:35:00"
        }
    ],
    "finished": False,
    "final_answer": ""
}
```

### Step 8 — Planner returns `FINISH`

On the next iteration:

```python
action = planner(state, tools)
```

Suppose the LLM determines that both tasks have been completed.

It returns:

```python
"FINISH"
```

The following condition becomes true:

```python
if action == "FINISH":
```

The agent generates its final answer.

```python
answer = format_answer(state)
```

Then:

```python
finish(state, answer)

break
```

### Step 9 — Return final state

```python
return state
```

The state is returned to `runner.py`.

The runner displays the final answer.

A possible final answer is:

```text
You rolled a 4.

The current date and time is 13-12-2026 10:35:00.
```

### Interactive agent execution simulator

Use this simulator to understand how the information changes during each stage of the agent's execution.

#### Multi-step agent simulator

##### 1 / 7 — Initialize state

**runner.py → loop.py → state.py**

The user request is stored in a new state dictionary.

| Current step | Actions | Observations |
|---:|---:|---:|
| 0 | 0 | 0 |

Current dictionary

```python
{
  "user_request": "Roll a dice and tell me the current time.",
  "current_step": 0,
  "max_steps": 5,
  "actions": [],
  "observations": [],
  "finished": False,
  "final_answer": ""
}
```

**can_continue(state):** True

##### 2 / 7 — First planner decision

**planner.py**

The planner selects roll_dice. The state is not yet updated.

| Current step | Actions | Observations |
|---:|---:|---:|
| 0 | 0 | 0 |

Current dictionary

```python
{
  "user_request": "Roll a dice and tell me the current time.",
  "current_step": 0,
  "max_steps": 5,
  "actions": [],
  "observations": [],
  "finished": False,
  "final_answer": ""
}
```

**can_continue(state):** True

##### 3 / 7 — First tool execution completed

**executor.py → mcp_client.py → server.py → loop.py**

The dice result is recorded and the execution counter increases to 1.

| Current step | Actions | Observations |
|---:|---:|---:|
| 1 | 1 | 1 |

Current dictionary

```python
{
  "user_request": "Roll a dice and tell me the current time.",
  "current_step": 1,
  "max_steps": 5,
  "actions": [
    "roll_dice"
  ],
  "observations": [
    {
      "step": 0,
      "action": "roll_dice",
      "observation": "4"
    }
  ],
  "finished": False,
  "final_answer": ""
}
```

**can_continue(state):** True

##### 4 / 7 — Second planner decision

**planner.py**

The planner receives the updated state and selects current_time.

| Current step | Actions | Observations |
|---:|---:|---:|
| 1 | 1 | 1 |

Current dictionary

```python
{
  "user_request": "Roll a dice and tell me the current time.",
  "current_step": 1,
  "max_steps": 5,
  "actions": [
    "roll_dice"
  ],
  "observations": [
    {
      "step": 0,
      "action": "roll_dice",
      "observation": "4"
    }
  ],
  "finished": False,
  "final_answer": ""
}
```

**can_continue(state):** True

##### 5 / 7 — Second tool execution completed

**executor.py → mcp_client.py → server.py → loop.py**

The time observation is recorded and the execution counter increases to 2.

| Current step | Actions | Observations |
|---:|---:|---:|
| 2 | 2 | 2 |

Current dictionary

```python
{
  "user_request": "Roll a dice and tell me the current time.",
  "current_step": 2,
  "max_steps": 5,
  "actions": [
    "roll_dice",
    "current_time"
  ],
  "observations": [
    {
      "step": 0,
      "action": "roll_dice",
      "observation": "4"
    },
    {
      "step": 1,
      "action": "current_time",
      "observation": "13-12-2026 10:35:00"
    }
  ],
  "finished": False,
  "final_answer": ""
}
```

**can_continue(state):** True

##### 6 / 7 — Planner returns FINISH

**planner.py → loop.py**

The planner decides that no further tools are needed.

| Current step | Actions | Observations |
|---:|---:|---:|
| 2 | 2 | 2 |

Current dictionary

```python
{
  "user_request": "Roll a dice and tell me the current time.",
  "current_step": 2,
  "max_steps": 5,
  "actions": [
    "roll_dice",
    "current_time"
  ],
  "observations": [
    {
      "step": 0,
      "action": "roll_dice",
      "observation": "4"
    },
    {
      "step": 1,
      "action": "current_time",
      "observation": "13-12-2026 10:35:00"
    }
  ],
  "finished": False,
  "final_answer": ""
}
```

**can_continue(state):** True

##### 7 / 7 — Generate final answer and finish

**runner.py → state.py → loop.py**

The final answer is stored. The loop breaks and returns the state.

| Current step | Actions | Observations |
|---:|---:|---:|
| 2 | 2 | 2 |

Current dictionary

```python
{
  "user_request": "Roll a dice and tell me the current time.",
  "current_step": 2,
  "max_steps": 5,
  "actions": [
    "roll_dice",
    "current_time"
  ],
  "observations": [
    {
      "step": 0,
      "action": "roll_dice",
      "observation": "4"
    },
    {
      "step": 1,
      "action": "current_time",
      "observation": "13-12-2026 10:35:00"
    }
  ],
  "finished": True,
  "final_answer": "You rolled a 4. The current date and time is 13-12-2026 10:35:00."
}
```

**can_continue(state):** False

Previous · Next stage · Reset

*Illustrative planner decisions and simulated tool results for learning purposes.*

### Complete state transition table

| Execution stage | Current step | Actions | Observations | Finished |
|---|---:|---:|---:|---|
| Initial state | 0 | 0 | 0 | `False` |
| First planner decision | 0 | 0 | 0 | `False` |
| Dice execution completed | 1 | 1 | 1 | `False` |
| Second planner decision | 1 | 1 | 1 | `False` |
| Time execution completed | 2 | 2 | 2 | `False` |
| Planner returns `FINISH` | 2 | 2 | 2 | `False` |
| Final answer stored | 2 | 2 | 2 | `True` |

Notice that the planner was called three times, but the current step is only two.

Why?

Because the current step is increased after tool execution, not after every planner decision.

When the planner returns `FINISH`, the code generates the final answer and breaks out of the loop without calling `next_step()`.

This distinction will be particularly important when we study `loop.py`.

---

## 13. How this architecture relates to LangGraph

One of our primary objectives is to understand Agentic AI architecture using core Python before relying on LangGraph.

Your current project manually implements several concepts that graph-based agent frameworks provide.

### Conceptual comparison

```text
Your Python Agent           LangGraph Agent

runner.py                   Graph invocation
    │                           │
    ▼                           ▼
create_state()              Initial state
    │                           │
    ▼                           ▼
planner()                   Planner node
    │                           │
    ▼                           ▼
execute_action()            Tool node
    │                           │
    ▼                           ▼
Update state                State update
    ↻                           ↻
While loop                  Cyclic routing
    │                           │
    ▼                           ▼
format_answer()             Final answer node
finish()                    END
```

### Mapping your Python files to LangGraph concepts

| Your implementation | Related LangGraph concept |
|---|---|
| State dictionary | Graph state |
| `planner()` | Planner or agent node |
| `execute_action()` | Tool execution node |
| `record_observation()` | State update |
| `while` loop | Cyclic graph execution |
| `if action == "FINISH"` | Conditional routing |
| `can_continue()` | Custom execution termination logic |
| `format_answer()` | Final answer generation node |
| `finish()` and `break` | Completion update and termination |
| `run_agent_loop()` | Graph execution |
| `runner.py` | Graph setup and invocation |

These are conceptual relationships rather than exact one-to-one implementations.

### Why learning this project before LangGraph is beneficial

When you eventually study LangGraph, you will encounter concepts such as nodes, edges, conditional edges, state, cyclic execution, and graph termination.

You are already learning the underlying purpose of those concepts.

For example, consider:

```python
while can_continue(state):
```

This is your manually implemented execution controller.

In a graph-based agent, a similar repeated execution pattern can be achieved through nodes and conditional edges.

```text
                  START
                    │
                    ▼
                Planner Node ◄───────┐
                    │                │
                    ▼                │
             Conditional Routing     │
               │           │         │
          Execute Tool    Finish     │
               │           │         │
               ▼           ▼         │
           Tool Node   Answer Node   │
               │           │         │
               ▼           ▼         │
          Update State    END        │
               │                     │
               └─────────────────────┘
```

You do not necessarily write a manual `while` loop inside your LangGraph application. The graph execution engine manages the transitions between nodes according to the graph configuration.

We will explore these relationships much more deeply in Phase 7.

---

## 14. Jupyter Notebook — Practical exercise for understanding file relationships

Before moving toward `executor.py`, let's perform a small Python exercise.

This exercise will demonstrate how different functions can cooperate without being responsible for the same task.

We will not require MCP, an API key, or an actual LLM for this example.

### Cell 1 — Create a simulated tool

```python
def roll_dice():

    return 4
```

This function simulates the responsibility of a tool inside `server.py`.

It returns a predefined result for learning purposes.

### Cell 2 — Create a simulated MCP client

```python
def execute_tool(tool_name):

    if tool_name == "roll_dice":

        return roll_dice()
```

This function receives a tool name and executes the corresponding function.

It simulates the communication and execution responsibility of `mcp_client.py`, without implementing actual MCP communication.

### Cell 3 — Create a simulated executor

```python
def execute_action(action):

    result = execute_tool(action)

    return str(result)
```

The executor receives an action, calls the tool execution function, and converts the result into a string.

### Cell 4 — Create a simulated planner

```python
def planner(state):

    if "roll_dice" not in state["actions"]:

        return "roll_dice"

    return "FINISH"
```

This function checks whether the dice-rolling action has already been recorded.

If not, it selects the action.

Otherwise, it returns `FINISH`.

This is a deterministic Python planner for learning purposes, not an LLM-based planner.

### Cell 5 — Import state management functions

```python
from state import (
    create_state,
    add_action,
    record_observation,
    next_step,
    can_continue,
    finish
)
```

We are reusing the original functions that you have already studied.

### Cell 6 — Connect all components using a while loop

```python
state = create_state(
    "Roll a dice."
)

while can_continue(state):

    action = planner(state)

    print("Planner Selected:", action)

    if action == "FINISH":

        result = state["observations"][-1]["observation"]

        finish(
            state,
            f"You rolled a {result}."
        )

        break

    observation = execute_action(action)

    add_action(state, action)

    record_observation(
        state,
        action,
        observation
    )

    next_step(state)


print("\nFinal Answer:")

print(state["final_answer"])
```

### Expected output

```text
Planner Selected: roll_dice
Planner Selected: FINISH

Final Answer:
You rolled a 4.
```

### Understanding the relationships

| Function | Simulated project component |
|---|---|
| `roll_dice()` | `server.py` |
| `execute_tool()` | `mcp_client.py` |
| `execute_action()` | `executor.py` |
| `planner()` | `planner.py` |
| State management functions | `state.py` |
| `while` loop | `loop.py` |
| Starting and printing the application | `runner.py` |

### Internal execution process

```text
planner(state)
      │
      ▼
"roll_dice"
      │
      ▼
execute_action("roll_dice")
      │
      ▼
execute_tool("roll_dice")
      │
      ▼
roll_dice()
      │
      ▼
4
      │
      ▼
Return observation "4"
      │
      ▼
Update State
      │
      ▼
planner(state)
      │
      ▼
"FINISH"
      │
      ▼
Generate Final Answer
```

This small exercise demonstrates the architectural relationships without introducing unnecessary complexity.

We will study the individual Python expressions in much greater detail during the upcoming phases.

---

## 15. Important distinction — Which components make the agent intelligent?

Not every component of an AI agent performs artificial intelligence.

Most components are ordinary Python software.

| Component | Uses an LLM directly? | Responsibility |
|---|---|---|
| `server.py` | No | Provides tools |
| `mcp_client.py` | No | Communicates with tools |
| `state.py` | No | Stores execution information |
| `executor.py` | No | Executes and processes results |
| `loop.py` | No direct LLM call | Controls execution |
| `planner.py` | Yes | Makes action-selection decisions |
| `runner.py` | Yes, inside `format_answer()` | Generates final response and coordinates application |

There are two LLM-calling functions in your project.

### LLM function 1 — Decision-making

```python
planner(state, tools)
```

Decides what should happen next.

### LLM function 2 — Answer generation

```python
format_answer(state)
```

Generates the final response.

### Comparing both LLM responsibilities

```text
                 LLM
                  │
       ┌──────────┴──────────┐
       │                     │
       ▼                     ▼
    Planner            Answer Generator
       │                     │
       ▼                     ▼
"What should I do?"    "What should I tell
                        the user?"
       │                     │
       ▼                     ▼
Tool name / FINISH     Natural Language
```

This separation of decision-making and answer generation is an important architectural feature of your project.

**Agentic AI is not simply an LLM. It is an LLM combined with execution control, state management, tools, and software logic.**

---

## 16. Phase 1 — Knowledge assessment

Before moving to Phase 2, test your understanding of the relationships between the files.

### Phase 1 knowledge assessment

**1. Which file controls repeated agent execution?**

- [ ] planner.py
- [ ] loop.py
- [ ] state.py
- [ ] executor.py

**Correct answer: loop.py**

loop.py controls the while loop and coordinates planning, execution and state updates.

**2. Which file decides the next action using an LLM?**

- [ ] server.py
- [ ] runner.py
- [ ] planner.py
- [ ] mcp_client.py

**Correct answer: planner.py**

planner.py receives the state and tool descriptions and asks the LLM to select the next action.

**3. Which file extracts useful information from an MCP tool result?**

- [ ] state.py
- [ ] executor.py
- [ ] planner.py
- [ ] server.py

**Correct answer: executor.py**

executor.py receives the structured result and extracts its text content.

**4. Where is the previous observation history stored?**

- [ ] state dictionary
- [ ] MCP server
- [ ] LLM API
- [ ] Tool descriptions

**Correct answer: state dictionary**

The observations list inside the state dictionary stores the results of previous actions.

**5. Which file passes planner and executor functions to the agent loop?**

- [ ] server.py
- [ ] state.py
- [ ] runner.py
- [ ] mcp_client.py

**Correct answer: runner.py**

runner.py passes function references into run_agent_loop().

**6. Does planner.py directly execute MCP tools?**

- [ ] Yes
- [ ] No

**Correct answer: No**

The planner selects the action. The executor and MCP client handle tool execution.

**7. If two tools are executed and then the planner returns FINISH, what is current_step?**

- [ ] 0
- [ ] 1
- [ ] 2
- [ ] 3

**Correct answer: 2**

The counter increases after each completed tool execution iteration, not after the FINISH decision.

**8. Which LangGraph concept is related to repeated planner and tool execution?**

- [ ] Embedding model
- [ ] Vector database
- [ ] Cyclic graph execution
- [ ] Document splitting

**Correct answer: Cyclic graph execution**

Cyclic routing allows the graph to repeatedly transition between planner and tool nodes.

**Final score:** ___ / 8

- 8 / 8: Excellent. You understand the main architectural relationships.
- Below 8 / 8: Review the explanations for the questions you answered incorrectly.

Reset assessment

---

## 17. Phase 1 — Final learning checklist

### Phase 1 learning objectives

0 / 9

- [ ] I understand the responsibilities of all seven Python files.
- [ ] I understand how server.py provides tools to the agent.
- [ ] I understand how mcp_client.py connects the runner and executor with the server.
- [ ] I understand how state.py shares execution information with the planner and final answer generator.
- [ ] I understand the difference between selecting and executing an action.
- [ ] I understand why loop.py is the core execution engine.
- [ ] I understand how runner.py connects all components.
- [ ] I understand how information travels throughout the agent execution lifecycle.
- [ ] I understand the conceptual relationship between this architecture and LangGraph.

When all nine objectives are checked: **All Phase 1 learning objectives completed.**

---

## 18. Final mental model of the entire project

| File | Fundamental question it answers |
|---|---|
| `server.py` | What tools can the agent use? |
| `mcp_client.py` | How can the agent communicate with those tools? |
| `state.py` | What has happened so far? |
| `planner.py` | What should the agent do next? |
| `executor.py` | How should the selected action be executed? |
| `loop.py` | How should the execution process continue or stop? |
| `runner.py` | How should all components be connected and started? |

```text
runner.py       → Start and coordinate

planner.py      → Decide

executor.py     → Execute

mcp_client.py   → Communicate

server.py       → Perform tool operation

state.py        → Remember

loop.py         → Repeat and control
```

The complete architecture can be understood through the following expression.

```text
LLM Decision-Making
        +
External Tool Capabilities
        +
Shared State
        +
Execution Loop
        +
Application Orchestration
        =
Stateful Agentic AI Application
```

We have now covered Phase 1 according to the uploaded teaching plan without repeating the complete line-by-line explanations of `state.py`, `mcp_client.py`, and `server.py`.

The execution scenarios and notebook examples are illustrative teaching examples based on your original source code. Your original seven files remain unchanged, and no actual MCP or LLM execution was performed during this lesson.

---

# Next phase — Phase 2: Detailed Explanation of `executor.py`

In Phase 2, our main focus will be the following code.

```python
if hasattr(result, "content"):

    if result.content:

        return result.content[0].text

return str(result)
```

We will thoroughly study:

- Python objects and attributes.
- The `hasattr()` function.
- Nested `if` conditions.
- Truthy and falsy values.
- List indexing and attribute access.
- Structured MCP tool results.
- Early return and fallback logic.
- Multiple additional Python scenarios.
- Jupyter Notebook practice exercises.
- Agentic AI tool execution and observation extraction.
- Conceptual relationships with LangGraph tool nodes and `ToolMessage`.

We will also briefly explain `async` and `await` specifically in the context of tool execution, as requested in your teaching plan.

**Start Phase 2 — executor.py**
