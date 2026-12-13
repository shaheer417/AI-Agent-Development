# Updated Teaching Plan — Stateful MCP-Based Agentic AI Loop

Based on your instructions, we will change our teaching methodology for this project. Instead of explaining every file equally, we will focus on the **Python logic, agentic execution architecture, decision-making, orchestration, and their relationships with LangGraph.**

Since you already understand `state.py`, `mcp_client.py`, and `server.py`, we will treat these files as existing building blocks rather than study them again in detail.

---

## 1. Which is the most important file in this project?

In terms of learning Agentic AI architecture, **`loop.py` is the most important file in your entire project**, followed closely by `planner.py` and `runner.py`.

### File importance ranking

| Rank | File | Importance | Visual score | Description |
|---:|---|---|---:|---|
| 1 | `loop.py` | Critical | 100 | Agent execution loop, orchestration, state transitions and stopping conditions. |
| 2 | `planner.py` | Critical | 100 | LLM-based decision-making, observation analysis and dynamic action selection. |
| 3 | `runner.py` | Very high | 95 | Application integration, function passing, final answer generation and execution entry point. |
| 4 | `executor.py` | High | 85 | Tool execution, asynchronous functions and result extraction. |
| 5 | `state.py` | Revision only | 80 | Shared state and execution history. |
| 6 | `mcp_client.py` | Connection only | 75 | Communication between the agent and MCP server. |
| 7 | `server.py` | Connection only | 70 | Provides the tools that the agent can execute. |

This ranking reflects the learning priority for your current project, rather than an objective measurement of each file's technical importance.

### Why is `loop.py` the most important file?

Because it connects the fundamental components of an iterative AI agent.

```text
Initialize State
       │
       ▼
Check Execution Condition
       │
       ▼
Plan Next Action ◄──────────────┐
       │                        │
       ▼                        │
Execute Action                  │
       │                        │
       ▼                        │
Receive Observation             │
       │                        │
       ▼                        │
Update State                    │
       │                        │
       ▼                        │
Increase Execution Step         │
       │                        │
       ▼                        │
Continue Execution? ── Yes ─────┘
       │
       No
       │
       ▼
Return State
```

Without the execution loop, your planner could select an action and your executor could execute it, but the agent would not have the mechanism to repeatedly plan, act, observe, and make subsequent decisions.

Your uploaded `loop.py` implements this iterative mechanism using core Python. (Source: `loop.py`, lines 11–61.)

| File | Mental model |
|---|---|
| `planner.py` | Brain of the agent |
| `loop.py` | Heart of the agent |
| `runner.py` | Central application coordinator |
| `executor.py` | Hands of the agent |
| `state.py` | Working memory of the agent |
| `mcp_client.py` | Communication bridge |
| `server.py` | Toolbox of the agent |

---

# 2. Updated teaching roadmap

| Phase | Topic | Explanation depth |
|---|---|---|
| Phase 1 | Project architecture and existing files | Brief |
| Phase 2 | `executor.py` | Detailed, targeted explanation |
| Phase 3 | `planner.py` | Very detailed |
| Phase 4 | `loop.py` | Maximum detail |
| Phase 5 | `runner.py` | Very detailed |
| Phase 6 | Complete end-to-end execution | Very detailed |
| Phase 7 | Relationship with LangGraph | Detailed |
| Phase 8 | Python and Agentic AI practice exercises | Detailed |
| Phase 9 | Limitations and future improvements | Focused |

---

## Phase 1 — Understanding the complete project architecture

**Files:** `state.py`, `mcp_client.py`, `server.py`

**Priority:** Brief revision and relationship building.

We will only cover:

- How `state.py` shares information with the planner, loop, and final answer generator.
- How `mcp_client.py` connects the executor and runner with the MCP server.
- How `server.py` provides tools to the agent.
- How information travels between all seven files.
- Function dependencies between different files.

We will not repeat the line-by-line Python explanations of these three files.

### Mental diagram

```text
                         runner.py
                  Application coordinator
                              │
                              ▼
                          loop.py
                  Agent execution controller
                              │
          ┌───────────────────┼───────────────────┐
          ↕                   ↕                   ↕
      planner.py          state.py           executor.py
                                                  ↕
                                            mcp_client.py
                                                  ↕
                                              server.py
```

---

## Phase 2 — Detailed explanation of `executor.py`

**Priority:** High

We will briefly explain asynchronous function execution.

```python
async def execute_action(action, client):

    result = await execute_tool(
        client,
        action
    )
```

We will focus on why `await` is required when communicating with an MCP tool, without going into advanced asynchronous programming theory.

### Main focus of this phase

```python
if hasattr(result, "content"):

    if result.content:

        return result.content[0].text

return str(result)
```

(Source: `executor.py`, lines 4–17.)

| Python concept | Explanation focus |
|---|---|
| `hasattr()` | Checking whether an object contains an attribute |
| Object attributes | Understanding `result.content` |
| Nested `if` conditions | Conditional execution |
| Truthiness | Checking whether content is empty |
| List indexing | Understanding `[0]` |
| Attribute access | Understanding `.text` |
| `return` | Returning a result and terminating a function |
| `str()` | Fallback conversion |
| MCP result structure | Understanding structured tool responses |

We will create additional Python scenarios using classes, objects, attributes, lists, and nested conditions to understand this logic thoroughly.

### Agentic AI and LangGraph relationship

- Tool execution layer.
- Tool result processing.
- Observation extraction.
- Normalizing tool responses.
- Conceptual relationship with LangGraph tool nodes and `ToolMessage`.
- Handling empty or unexpected tool results.

---

## Phase 3 — Detailed explanation of `planner.py`

**Priority:** Critical — maximum attention.

This phase will teach you how an LLM makes decisions inside an AI agent.

### Part A — Python programming concepts

We will thoroughly explain:

```python
def build_tool_descriptions(tools):

    descriptions = ""

    for tool in tools:

        descriptions += f"""
Tool:
{tool.name}

Description:
{tool.description}

----------------------------
"""

    return descriptions
```

Our focus will be on functions, parameters, empty strings, `for` loops, object attributes, f-strings, multiline strings, and string concatenation.

### Part B — Understanding the planner function

```python
def planner(state, tools):
```

We will explain how the planner receives the agent's current state and available tools.

Special attention will be given to:

```python
{state["user_request"]}

{state["actions"]}

{state["observations"]}

{tool_descriptions}
```

These values provide the context from which the LLM decides its next action. (Source: `planner.py`, lines 31–61.)

### Part C — Understanding the planner prompt

We will analyze every rule inside the original prompt.

| Planner rule | Agentic AI concept |
|---|---|
| Choose only one next action | Sequential decision-making |
| Never repeat completed actions | Action history awareness |
| Use previous observations | Observation-based planning |
| Return `FINISH` when satisfied | Task completion decision |
| Return only the tool name | Action selection protocol |
| Do not explain | Constrained LLM output |

We will also examine the limitations of relying on prompt instructions without programmatic validation.

### Part D — LLM communication and response extraction

```python
response = client.chat.completions.create(
    ...
)
```

```python
return response.choices[0].message.content.strip()
```

We will understand the structure of the LLM response, nested attribute access, list indexing, and the `strip()` method.

### Part E — Agentic AI and LangGraph relationship

We will study the relationship between your planner and:

- LLM-based decision-making.
- Dynamic tool selection.
- ReAct-style execution.
- Planner nodes.
- Conditional routing.
- Observation-based replanning.
- Agent termination decisions.

We will also understand the difference between your custom text-based action selection and structured tool calling.

---

## Phase 4 — Detailed explanation of `loop.py`

**Priority:** Highest — core focus of the project.

This will be the most important phase of our learning.

We will briefly cover `async` and `await`, but our main focus will be the following Python logic.

### Core expressions to study

```python
state = create_state(user_request)
```

```python
while can_continue(state):
```

```python
action = planner(state, tools)
```

```python
if action == "FINISH":

    answer = format_answer(state)

    finish(state, answer)

    break
```

```python
observation = await execute_action(
    action,
    client
)
```

```python
add_action(state, action)

record_observation(
    state,
    action,
    observation
)

next_step(state)
```

```python
return state
```

### Python concepts we will study

| Python concept | Explanation depth |
|---|---|
| Functions as parameters | Very detailed |
| `while` loop | Maximum detail |
| Boolean conditions | Very detailed |
| `if` condition | Detailed |
| `break` keyword | Very detailed |
| Mutable dictionaries | Connection with previous learning |
| Function calling sequence | Very detailed |
| State transitions | Maximum detail |
| `async` and `await` | Brief and practical |
| `return` statement | Detailed |
| Execution control | Maximum detail |

### Interactive learning scenarios

We will manually trace different execution scenarios.

| Scenario | Learning objective |
|---|---|
| Single-tool request | One execution iteration |
| Two-tool request | Multiple execution iterations |
| Three-tool request | Repeated planning |
| Planner returns `FINISH` immediately | Early termination |
| Maximum steps reached | Execution budget exhaustion |
| Invalid tool selected | Error handling limitations |
| Repeated action selected | Planner reliability |
| Empty tool observation | Handling unexpected results |

For every scenario, we will create a state transition table and follow the values of `current_step`, `actions`, `observations`, `finished`, and `final_answer`.

### Agentic AI and LangGraph relationship

We will understand how your Python `while` loop conceptually relates to cyclic graph execution in LangGraph.

```text
Your Python Agent                 LangGraph Agent

create_state()                    START
       │                            │
       ▼                            ▼
while can_continue()              Graph execution
       │                            │
       ▼                            ▼
planner()                         Planner node
       │                            │
       ▼                            ▼
execute_action()                  Tool node
       │                            │
       ▼                            ▼
Update state                      State update
       │                            │
       ▼                            ▼
Repeat or finish                  Conditional edge or END
```

---

## Phase 5 — Detailed explanation of `runner.py`

**Priority:** Critical — maximum attention.

This phase will focus on how the entire application is assembled and executed.

### Part A — Application integration

We will understand how the following components are imported and connected.

```python
from planner import planner
from executor import execute_action
from loop import run_agent_loop
```

We will not unnecessarily repeat the environment configuration and OpenAI client setup already covered in `planner.py`.

### Part B — Final answer generation

```python
def format_answer(state):
```

We will explain how the final answer generator accesses the user's request, performed actions, and recorded observations.

We will also understand the important difference between the two LLM calls in your project.

| Planner LLM | Final answer LLM |
|---|---|
| Decides the next action | Generates the final response |
| Returns a tool name or `FINISH` | Returns natural language |
| Can be called repeatedly | Called when the planner selects `FINISH` |
| Controls agent decisions | Communicates results to the user |

### Part C — Python concepts inside `main()`

```python
async def main():
```

Our main focus will be:

```python
for tool in tools:
    print(tool.name)
```

```python
user_request = input("\nUser : ")
```

And especially:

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

(Source: `runner.py`, lines 60–92.)

### Most important Python concept in `runner.py`

**Passing functions as arguments to another function.**

Notice the difference:

```python
planner
execute_action
format_answer
```

Instead of:

```python
planner()
execute_action()
format_answer()
```

We will thoroughly study why functions can be passed as objects, how `run_agent_loop()` receives them, and how it executes them internally.

We will also cover:

| Python concept | Focus |
|---|---|
| First-class functions | Very detailed |
| Higher-order functions | Very detailed |
| Passing function references | Very detailed |
| Dependency injection pattern | Detailed |
| `for` loops | Detailed |
| `input()` | Detailed |
| Variable scope | Detailed |
| Module execution | Detailed |
| `__name__` | Detailed |
| `__main__` | Detailed |
| `asyncio.run()` | Practical explanation |

### Part D — Application entry point

```python
if __name__ == "__main__":
    asyncio.run(main())
```

We will explain why this condition is used and what happens when the file is executed directly versus imported into another Python file.

### Agentic AI and LangGraph relationship

We will connect this file with application orchestration, graph invocation, dependency management, tool registration, final response generation, and the responsibilities of an agent's entry point.

---

## Phase 6 — Complete end-to-end execution

In this phase, we will combine all seven files.

We will simulate the following user request:

```text
Generate a password, roll a dice, and tell me the current time.
```

We will trace:

1. Application initialization.
2. MCP connection and tool discovery.
3. User request input.
4. State creation.
5. First planner decision.
6. Tool execution.
7. Observation extraction.
8. State update.
9. Subsequent planner decisions.
10. Planner returning `FINISH`.
11. Final answer generation.
12. MCP disconnection.

For every iteration, we will inspect the complete state dictionary, planner inputs, selected action, observation, and current step.

The tool order will be illustrative because the original planner dynamically selects the next action through an LLM.

---

## Phase 7 — Connecting the project with LangGraph

We will dedicate a separate phase to understanding how the concepts you are implementing manually relate to the concepts provided by LangGraph.

| Your current implementation | Related LangGraph concept |
|---|---|
| `state.py` | Graph state |
| `planner.py` | Planner or agent node |
| `executor.py` | Tool execution node |
| `loop.py` | Graph execution and cyclic edges |
| `can_continue()` | Conditional routing and termination |
| `record_observation()` | State updates and tool results |
| `FINISH` | Routing toward `END` |
| `format_answer()` | Final response node |
| `runner.py` | Graph setup and invocation |
| `mcp_client.py` | External tool integration |
| `server.py` | MCP tool provider |

These are conceptual relationships, not exact one-to-one equivalents.

We will first understand the architecture using core Python before moving toward implementing equivalent behavior using LangGraph.

---

## Phase 8 — Python practice exercises

We will create Jupyter Notebook-compatible exercises specifically targeting the important Python logic in these files.

| Exercise topic | Related file |
|---|---|
| Object attributes and `hasattr()` | `executor.py` |
| Nested conditions | `executor.py` |
| Extracting structured results | `executor.py` |
| Building dynamic strings using loops | `planner.py` |
| Dynamic prompt generation | `planner.py` |
| List comprehension and action filtering | `planner.py` |
| Passing functions as arguments | `runner.py` |
| Higher-order functions | `runner.py` |
| Callback functions | `runner.py` |
| Controlled `while` loops | `loop.py` |
| Conditional termination | `loop.py` |
| Multi-step state transitions | `loop.py` |
| Simulated agent execution | All files combined |

Every exercise will contain complete Python code, expected outputs, line-by-line explanations, internal execution tables, and practical Agentic AI relationships.

---

## Phase 9 — Limitations and future improvements

After thoroughly understanding the original project, we will analyze its limitations.

These include:

- Validating LLM-selected tool names.
- Handling tool execution errors.
- Handling tools that require arguments.
- Preventing unintended repeated actions.
- Handling maximum-step termination without a final answer.
- Processing multiple tool content items.
- Ensuring MCP connections close when errors occur.
- Understanding synchronous LLM calls inside asynchronous execution.
- Protecting sensitive tool results, such as generated passwords.

We will not modify your original implementation during the initial teaching phases.

---

# 3. Updated teaching methodology

For the four main files, we will follow this methodology.

| No. | Methodology | Explanation |
|---|---|---|
| 01 | **Original source code** | Preserve your uploaded code without modification. |
| 02 | **Purpose and responsibilities** | Understand why the file exists in the architecture. |
| 03 | **Beginner-friendly line-by-line explanation** | Focus on important Python logic rather than repeating familiar concepts. |
| 04 | **Internal execution process** | Substitute actual values into functions, conditions and expressions. |
| 05 | **Simple mental diagrams** | Visualize execution flow and relationships between files. |
| 06 | **Multiple Python scenarios** | Strengthen understanding of functions, loops, conditions and data structures. |
| 07 | **Agentic AI relationship** | Understand the architectural purpose behind the Python logic. |
| 08 | **LangGraph relationship** | Connect manually implemented concepts with framework concepts. |
| 09 | **Jupyter Notebook practice** | Execute independent examples to reinforce learning. |
| 10 | **Limitations and improvements** | Understand what the original code provides and what is missing. |

## 4. Proposed teaching time distribution

| File | Teaching time distribution |
|---|---:|
| loop.py | 30% |
| planner.py | 25% |
| runner.py | 25% |
| executor.py | 15% |
| state.py, mcp_client.py, server.py | 5% |

*Proposed distribution of file-specific teaching attention.*

---

## 5. Expected learning outcome

After completing this teaching plan, you should be able to understand how an AI agent:

- Maintains its working state.
- Dynamically selects tools using an LLM.
- Executes tools through MCP.
- Processes structured tool results.
- Uses previous observations to make subsequent decisions.
- Repeatedly executes actions using a Python `while` loop.
- Determines when its task is completed.
- Generates a final answer from its execution history.
- Connects independent Python modules into a complete agent architecture.
- Relates these core Python concepts to LangGraph.

**Our primary objective is not just to understand seven Python files. It is to understand how an Agentic AI execution engine works internally using core Python, before relying on frameworks such as LangGraph.**

This is the proposed updated plan. Once you approve it, we will begin with **Phase 1 — Understanding the Complete Project Architecture and Relationships Between All Seven Files.**
