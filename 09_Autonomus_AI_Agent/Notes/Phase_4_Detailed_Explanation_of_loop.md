# Phase 4 — Detailed Explanation of `loop.py`

## Stateful MCP-Based Agentic AI Loop — Core Execution Engine

In Phase 1, we understood the architecture and relationships between all seven Python files.

In Phase 2, we understood how `executor.py` executes a selected action and extracts the tool observation.

In Phase 3, we understood how `planner.py` generates dynamic prompts, communicates with the LLM, and decides the next action.

Now, in Phase 4, we will understand **how all these independent components work together to create a continuously executing, stateful AI agent.**

As requested, we will not spend too much time explaining the basic syntax of the `while` loop. Instead, our maximum attention will be given to:

- Relationships between imported files and functions.
- Passing functions from `runner.py` into `loop.py`.
- Complete information flow between the planner, executor, and state.
- Observation-based replanning.
- Multiple agent execution scenarios.
- Practical Jupyter Notebook implementations.
- LangGraph nodes, conditional edges, cyclic execution, and termination.

We will keep `async` and `await` explanations brief.

---

## 1. Current learning progress

### Agentic AI learning roadmap

Phase 4 of 9

| Phase | Progress |
|---|---|
| Phase 1 — Complete project architecture | Covered |
| Phase 2 — executor.py | Covered |
| Phase 3 — planner.py | Covered, including 16 practice exercises |
| **Phase 4 — loop.py** | Current lesson — Core execution engine (Current phase) |
| Phase 5 — runner.py | Application orchestration |
| Phase 6 — End-to-end execution | Complete application flow |
| Phase 7 — Relationship with LangGraph | Graph-based agents |
| Phase 8 — Python practice exercises | Practical implementations |
| Phase 9 — Limitations and improvements | Production readiness |

---

# Part 1 — Understanding the architecture of `loop.py`

## 2. Complete original source code

I have reopened your original project files and approved teaching plan. The following is your original `loop.py`, including its existing comments.

```python
from state import (
    create_state,
    add_action,
    record_observation,
    next_step,
    can_continue,
    finish
)


async def run_agent_loop(
    user_request,
    planner,
    execute_action,
    format_answer,
    tools,
    client
):

    state = create_state(user_request)
# While can_continue: "This is the heart of our agent.“

    while can_continue(state):
#The planner decides what to do next.

        action = planner(state, tools)

        print("Planner Selected:", action)

        if action == "FINISH":

            answer = format_answer(state)

            finish(state, answer)

            break
# We execute that action.

        observation = await execute_action(
            action,
            client
        )
# We add that action in state

        add_action(
            state,
            action
        )
#    	We remember what happened.

        record_observation(
            state,
            action,
            observation
        )
#	We move to the next iteration.
     

        next_step(state)

    return state
```

Your `loop.py` can be divided into eight logical responsibilities.

| Section | Responsibility |
|---|---|
| Imports | Access state management functions |
| Function parameters | Receive the components required for execution |
| State initialization | Create the agent's working memory |
| Continuation condition | Determine whether execution can continue |
| Planning | Obtain the next selected action |
| Completion branch | Generate the final answer and terminate |
| Execution and state updates | Execute tools and record observations |
| Return statement | Return the complete execution state |

---

## 3. Why is `loop.py` the heart of our AI agent?

Consider the responsibilities of the files we have already studied.

| File | Responsibility | Mental model |
|---|---|---|
| `planner.py` | Decide the next action | Decision-maker |
| `executor.py` | Execute the selected action and extract its result | Action performer |
| `state.py` | Maintain execution information | Working memory |
| `mcp_client.py` | Communicate with the MCP server | Communication bridge |
| `server.py` | Provide actual tools | External capabilities |
| `runner.py` | Initialize and connect application components | Application coordinator |
| `loop.py` | Coordinate repeated planning, execution, and completion | Execution engine |

Individually, these components cannot provide the complete iterative behavior of your agent.

For example, your planner can decide:

```python
"roll_dice"
```

Your executor can execute that action and return:

```python
"4"
```

Your state functions can record that information.

However, another component must decide:

- When should the planner be called again?
- When should the executor be called?
- When should the state be updated?
- When should the agent generate its final answer?
- When must execution stop?

That component is `loop.py`.

### Complete architectural mental diagram

```text
runner.py
Initialize application and pass dependencies
        │
        ▼
loop.py — Execution engine
        │
        ▼
create_state(user_request)
        │
        ▼
can_continue(state)
        │
        ▼
planner.py
Decide next action
        │
        ├── Tool selected
        │       │
        │       ▼
        │   executor.py
        │       │
        │       ▼
        │   mcp_client.py
        │       │
        │       ▼
        │   server.py
        │       │
        │       ▼
        │   Return tool result through client and executor
        │       │
        │       ▼
        │   state.py
        │   Record action, observation and next step
        │       │
        │       └── Repeat continuation check and planning
        │
        └── FINISH selected
                │
                ▼
            format_answer()
            Provided by runner.py
                │
                ▼
            finish(state, answer)
                │
                ▼
            break
                │
                ▼
            Terminate execution
                │
                ▼
            return state
                │
                ▼
            runner.py
            Receive returned state, print final answer and disconnect
```

The loop also exits and returns state when can_continue() becomes False because the execution budget is exhausted.

**The intelligence of the planner and the capabilities of the executor become an iterative AI agent when they are connected through an execution loop and shared state.**

---

## 4. Understanding the imports from `state.py`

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

You have already studied these six functions thoroughly, so we will concentrate on why `loop.py` needs them.

| Imported function | When `loop.py` calls it | Effect |
|---|---|---|
| `create_state()` | Before execution begins | Creates the initial state dictionary |
| `can_continue()` | Before each iteration | Checks whether another iteration is permitted |
| `add_action()` | After successful tool execution | Records the selected action |
| `record_observation()` | After recording the action | Records the tool result |
| `next_step()` | After recording the observation | Increases the execution counter |
| `finish()` | When the planner returns `FINISH` | Stores the final answer and marks completion |

### Important architectural observation

Your `loop.py` imports functions from only one of your project modules:

```python
state.py
```

It does not directly import:

```python
from planner import planner

from executor import execute_action

from runner import format_answer

from mcp_client import Client
```

However, it still uses the planner, executor, answer formatter, and connected client.

How is this possible?

The answer is one of the most important Python architectural concepts in this phase: **passing functions and objects as arguments.**

---

# Part 2 — How `runner.py` connects all the files with `loop.py`

## 5. Understanding the six parameters of `run_agent_loop()`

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

The function receives six arguments from `runner.py`.

Three of them are callable functions. The remaining three provide information or an existing connection.

| Parameter | Data or function? | Original source |
|---|---|---|
| `user_request` | String | `input()` in `runner.py` |
| `planner` | Function | `planner.py` |
| `execute_action` | Asynchronous function | `executor.py` |
| `format_answer` | Function | Defined inside `runner.py` |
| `tools` | Collection of tool objects | `discover_tools()` in `mcp_client.py` |
| `client` | Connected MCP client object | `connect()` in `mcp_client.py` |

### Relevant code from `runner.py`

Your runner imports the required functions.

```python
from mcp_client import (
    connect,
    disconnect,
    discover_tools
)

from planner import planner
from executor import execute_action
from loop import run_agent_loop
```

It creates the MCP connection and discovers available tools.

```python
client = await connect()

tools = await discover_tools(client)
```

It receives the user's request.

```python
user_request = input("\nUser : ")
```

Finally, it calls the execution loop.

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

### Complete argument mapping

| Arguments from runner.py | Parameters in loop.py |
|---|---|
| `user_request` — User's objective | `user_request` |
| `planner` — Decision function | `planner` |
| `execute_action` — Execution function | `execute_action` |
| `format_answer` — Answer function | `format_answer` |
| `tools` — Discovered tool objects | `tools` |
| `client` — MCP connection | `client` |

When Python executes `run_agent_loop()`, its local parameters receive references to the supplied objects and functions.

The loop can then call those functions whenever necessary.

---

## 6. Why do we pass `planner` instead of `planner()`?

Look carefully at the original function call.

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

We are passing:

```python
planner
```

We are not passing:

```python
planner()
```

This distinction is extremely important.

| Expression | Meaning |
|---|---|
| `planner` | A reference to the function |
| `planner(state, tools)` | Executes the function and obtains its returned value |
| `execute_action` | A reference to the asynchronous function |
| `await execute_action(action, client)` | Calls and awaits that function |

### Jupyter Notebook — Example 1: Passing a function into another function

```python
def select_action():

    return "roll_dice"


def agent_engine(planner_function):

    action = planner_function()

    print("Selected Action:", action)


agent_engine(select_action)
```

Expected output:

```text
Selected Action: roll_dice
```

### Internal execution

```python
def select_action():
```

Creates a function that returns a predefined action.

```python
def agent_engine(planner_function):
```

Creates another function capable of receiving a function as an argument.

```python
agent_engine(select_action)
```

Passes the `select_action` function itself into `agent_engine()`.

Inside `agent_engine()`:

```python
action = planner_function()
```

executes the supplied function.

Because `planner_function` refers to `select_action`, the returned value is:

```python
"roll_dice"
```

### Mental diagram

```text
select_action function
           │
           │ Pass function reference
           ▼
agent_engine(planner_function)
           │
           ▼
planner_function()
           │
           ▼
Execute select_action()
           │
           ▼
Return "roll_dice"
```

Your original `loop.py` uses precisely this Python principle.

```python
action = planner(state, tools)
```

The name `planner` refers to the function provided by `runner.py`.

### Jupyter Notebook — Example 2: Replace the planner without changing the engine

```python
def dice_planner():

    return "roll_dice"


def time_planner():

    return "current_time"


def agent_engine(planner_function):

    action = planner_function()

    print("Selected Action:", action)


agent_engine(dice_planner)

agent_engine(time_planner)
```

Expected output:

```text
Selected Action: roll_dice
Selected Action: current_time
```

The `agent_engine()` implementation remains unchanged.

Only the supplied function changes.

### Relationship with your Agentic AI project

Your original loop is capable of receiving:

```text
An actual LLM-based planner
```

or:

```text
A deterministic Python planner
```

or:

```text
A simulated planner used for automated testing
```

provided that each function follows the interface expected by the loop.

This is a simple example of **dependency injection** and **first-class functions**.

It also helps avoid a circular dependency between `runner.py` and `loop.py`: the runner imports the loop and supplies its own `format_answer()` function, so the loop does not need to import the runner.


---
---


# Understanding Function Passing and Circular Dependencies in Your Agentic AI Project

I have checked your original `runner.py`, `loop.py`, `planner.py`, `executor.py`, `mcp_client.py`, and `state.py` files again.

**The original statement is correct. There is no conceptual mistake.**

> It also helps avoid a circular dependency between `runner.py` and `loop.py`: the runner imports the loop and supplies its own `format_answer()` function, so the loop does not need to import the runner.

More precisely, your implementation avoids a **circular import** between these two Python modules by passing functions as arguments.

This is an excellent opportunity to understand four closely related Python concepts: first-class functions, higher-order functions, function references, and dependency injection.

We will understand them using your original project code.

---

## 1. What is a circular dependency?

A circular import occurs when two Python modules attempt to import each other, directly or indirectly.

Imagine that your files were organized in the following way.

### Problematic architecture

```text
runner.py
    │  ▲
    │  │  Imports each other
    ▼  │
loop.py
```

Circular import risk

### Your original architecture

```text
runner.py
    │
    │ Imports loop
    │ Passes functions
    ▼
loop.py
```

No reverse import required

### Hypothetical problematic implementation

Inside `runner.py`:

```python
from loop import run_agent_loop


def format_answer(state):

    # Generate final answer
    ...
```

Inside `loop.py`:

```python
from runner import format_answer
```

Now `runner.py` needs to import `loop.py`, while `loop.py` also needs to import `runner.py`.

When Python imports these modules, it may attempt to access `format_answer()` before `runner.py` has finished defining it.

This can produce an error such as:

```text
ImportError: cannot import name 'format_answer'
from partially initialized module 'runner'
(most likely due to a circular import)
```

Circular imports do not always produce errors, but this particular top-level import arrangement can fail because of module initialization order.

### Your original implementation solves this problem differently

Your `runner.py` imports:

```python
from loop import run_agent_loop
```

But your `loop.py` does not import `format_answer()` from `runner.py`.

Instead, the runner supplies the already-defined function as an argument.

---

## 2. Understanding the most important expression in `runner.py`

Here is your original function call.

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

And here is the original function definition inside `loop.py`.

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

Notice that Python connects the arguments supplied by `runner.py` with the parameters defined by `loop.py`.

| **runner.py — Arguments** | | **loop.py — Parameters** |
|---|:---:|---|
| `user_request` — String | → | `user_request` |
| `planner` — Function reference | → | `planner` |
| `execute_action` — Async function reference | → | `execute_action` |
| `format_answer` — Function reference | → | `format_answer` |
| `tools` — Tool collection | → | `tools` |
| `client` — MCP client object | → | `client` |

There are three function references being passed:

```python
planner

execute_action

format_answer
```

These functions are not executed when they are passed as arguments.

They become available inside `run_agent_loop()` and can be executed whenever the loop needs them.

### Fundamental difference

| Passing a function | Calling a function |
|---|---|
| `planner` | `planner(state, tools)` |
| `execute_action` | `execute_action(action, client)` |
| `format_answer` | `format_answer(state)` |
| Supplies the function itself | Executes the function |
| No function body executed yet | Function body executes when called or awaited as appropriate |

In simple words, **`runner.py` supplies the capabilities, whereas `loop.py` decides when to use those capabilities.**

---

## 3. Understanding where all six arguments originate

Before studying the execution process, we need to understand where `runner.py` obtains each argument.

### Original imports inside `runner.py`

```python
from mcp_client import (
    connect,
    disconnect,
    discover_tools
)

from planner import planner
from executor import execute_action
from loop import run_agent_loop
```

Notice that `format_answer()` is not imported because it is defined inside `runner.py` itself.

### Original code inside `main()`

```python
async def main():

    client = await connect()

    tools = await discover_tools(client)

    print()
    print("Available Tools")
    print("----------------")

    for tool in tools:
        print(tool.name)

    user_request = input("\nUser : ")

    state = await run_agent_loop(
        user_request,
        planner,
        execute_action,
        format_answer,
        tools,
        client
    )

    print()
    print("Final Answer:")
    print(state["final_answer"])

    await disconnect(client)
```

### Origin of each argument

| Argument | Where it originates |
|---|---|
| `user_request` | `input()` inside `runner.py` |
| `planner` | Imported from `planner.py` |
| `execute_action` | Imported from `executor.py` |
| `format_answer` | Defined inside `runner.py` |
| `tools` | Returned by `discover_tools(client)` |
| `client` | Returned by `connect()` |

### Complete mental diagram

```text
planner.py                  executor.py
planner                     execute_action
    │                            │
    │       mcp_client.py        │       runner.py
    │       client, tools        │       format_answer, user_request
    │            │               │             │
    └────────────┴───────┬───────┴─────────────┘
                         ▼
                 runner.py — main()
         Collects all six dependencies
                         │
                         ▼
                      loop.py
                run_agent_loop(...)
     Receives all six arguments and coordinates their execution.
```

---

## 4. First function relationship — `planner.py` and `loop.py`

### Step 1 — Import the planner inside `runner.py`

```python
from planner import planner
```

This makes the original `planner()` function available inside `runner.py`.

### Step 2 — Pass the planner into the execution engine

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

The second argument is:

```python
planner
```

It is a reference to the original function defined inside `planner.py`.

### Step 3 — Receive the function inside `loop.py`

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

The local parameter `planner` now refers to the original function supplied by the runner.

### Step 4 — Execute the supplied planner function

```python
action = planner(state, tools)
```

Python now executes the original function from `planner.py`.

Recall its implementation structure:

```python
def planner(state, tools):

    tool_descriptions = build_tool_descriptions(tools)

    # Construct dynamic prompt

    # Communicate with the LLM

    return response.choices[0].message.content.strip()
```

The intermediate prompt and API code are omitted here because we have already studied them in Phase 3.

Suppose the LLM returns:

```python
"roll_dice"
```

That value is returned to `loop.py` and assigned to:

```python
action = "roll_dice"
```

### Mental diagram

```text
planner.py
    │
    │ Defines planner()
    ▼
runner.py
    │
    │ Imports planner
    │ Passes planner function reference
    ▼
run_agent_loop()
    │
    │ Calls planner(state, tools)
    ▼
Original planner() executes
    │
    │ Returns "roll_dice"
    ▼
loop.py

action = "roll_dice"
```

Notice that importing a function, passing a function, and executing a function are three separate operations.

---

## 5. Second function relationship — `executor.py` and `loop.py`

The same Python concept applies to your executor.

### Step 1 — Import the execution function

Inside `runner.py`:

```python
from executor import execute_action
```

### Step 2 — Pass the execution function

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

Here:

```python
execute_action
```

is a function reference.

### Step 3 — Execute that function inside `loop.py`

```python
observation = await execute_action(
    action,
    client
)
```

Suppose the planner has selected:

```python
action = "roll_dice"
```

The loop effectively calls the original function defined inside `executor.py`.

### Original `executor.py` function

```python
from mcp_client import execute_tool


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

Notice that `executor.py` receives two arguments from `loop.py`.

| Argument | Contains |
|---|---|
| `action` | `"roll_dice"` |
| `client` | Existing MCP client object |

The executor subsequently calls another imported function.

```python
result = await execute_tool(
    client,
    action
)
```

### Original function inside `mcp_client.py`

```python
async def execute_tool(
    client,
    tool_name,
    arguments=None
):

    """
    Execute a tool.
    """

    if arguments is None:

        arguments = {}

    result = await client.call_tool(

        tool_name,

        arguments

    )

    return result
```

Eventually, the MCP server executes the actual dice function.

### Original function inside `server.py`

```python
@mcp.tool()
def roll_dice():

    """Roll a six-sided dice."""

    return random.randint(1,6)
```

Suppose the generated result is `4`.

The result travels back through the MCP client and executor until `loop.py` receives:

```python
observation = "4"
```

### Complete execution relationship

```text
runner.py
Pass execute_action
Supplies the function reference.
    │
    ▼
loop.py
await execute_action(action, client)
Calls the supplied function.
    │
    ▼
executor.py
await execute_tool(client, action)
Requests MCP tool execution.
    │
    ▼
mcp_client.py
await client.call_tool("roll_dice", {})
Communicates with the MCP server.
    │
    ▼
server.py
roll_dice()
Example result: 4.
    │
    ▼
mcp_client.py
return result
Returns the structured tool result.
    │
    ▼
executor.py
return result.content[0].text
Extracts "4" from the result.
    │
    ▼
loop.py
observation = "4"
Receives the processed observation.
```

Again, `loop.py` does not need to import `executor.py` directly because it already receives the function from `runner.py`.

---

## 6. Third function relationship — `format_answer()` and circular imports

This is the most important relationship for understanding your original question.

Unlike `planner()` and `execute_action()`, the function `format_answer()` is defined inside `runner.py` itself.

### Complete original function inside `runner.py`

```python
def format_answer(state):

    prompt = f"""
The user asked:

{state["user_request"]}

Actions performed:

{state["actions"]}

Observations:

{state["observations"]}

Answer the user naturally.

Do not mention internal planning.
Do not mention state.
Do not mention tools.
"""

    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content.strip()
```

This function generates the final natural-language answer.

However, the decision about **when to execute this function** belongs to `loop.py`.

### How does the loop receive this function?

Inside `runner.py`:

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

The fourth argument is:

```python
format_answer
```

The loop receives it through its fourth parameter.

### How does the loop execute this function?

Inside `loop.py`:

```python
if action == "FINISH":

    answer = format_answer(state)

    finish(state, answer)

    break
```

When the planner returns:

```python
"FINISH"
```

the loop executes:

```python
answer = format_answer(state)
```

This calls the original function defined inside `runner.py`.

Suppose it returns:

```python
"You rolled a 4."
```

That value is assigned to:

```python
answer
```

The next function:

```python
finish(state, answer)
```

belongs to `state.py`.

### Original `finish()` function

```python
def finish(state, answer):
    state["final_answer"] = answer
    state["finished"] = True
```

The final answer is stored inside the state dictionary.

### Complete mental diagram

```text
runner.py
    │
    │ Defines format_answer()
    │ Passes format_answer reference
    ▼
loop.py
    │
    │ Receives format_answer parameter
    │
    ▼
Planner returns FINISH
    │
    ▼
answer = format_answer(state)
    │
    ▼
Original function in runner.py executes
    │
    ▼
Returns "You rolled a 4."
    │
    ▼
loop.py
    │
    ▼
finish(state, answer)
    │
    ▼
state.py updates state
    │
    ▼
break
    │
    ▼
return state
```

**Although `loop.py` executes a function defined in `runner.py`, it does not import `runner.py`.**

That is the fundamental reason why this architecture avoids the reverse import dependency.

---

## 7. Important Python concept — Do the function names have to be identical?

No.

Your original implementation uses identical names for the arguments and parameters.

```python
planner
```

```python
execute_action
```

```python
format_answer
```

However, the parameters could have completely different names.

### Alternative teaching example

```python
async def run_agent_loop(
    user_request,
    planning_function,
    execution_function,
    answer_function,
    tools,
    client
):

    state = create_state(user_request)

    while can_continue(state):

        action = planning_function(state, tools)

        if action == "FINISH":

            answer = answer_function(state)

            finish(state, answer)

            break

        observation = await execution_function(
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

The runner could still call it using:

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

Python would perform the following mapping:

| Supplied argument | Received parameter |
|---|---|
| `planner` | `planning_function` |
| `execute_action` | `execution_function` |
| `format_answer` | `answer_function` |

This alternative preserves the core execution behavior for the original positional call, although the debug print has been omitted and the keyword parameter names have changed.

It demonstrates that **Python passes references to function objects, not merely their names as strings.**

---

## 8. Important clarification — Three different uses of `client`

While studying function passing, it is also important to understand the scope of the `client` variable.

Your project contains two kinds of client objects.

| Location | Client type | Responsibility |
|---|---|---|
| `runner.py` — module-level `client` | OpenAI client | Final answer generation |
| `runner.py` — local `client` inside `main()` | MCP client | Tool communication |
| `planner.py` — module-level `client` | OpenAI client | Planning decisions |
| `loop.py` — `client` parameter | MCP client | Passed to the executor |
| `executor.py` — `client` parameter | MCP client | Passed to `execute_tool()` |

When `loop.py` executes:

```python
observation = await execute_action(
    action,
    client
)
```

it supplies the MCP client.

However, when it executes:

```python
answer = format_answer(state)
```

the `format_answer()` function accesses the module-level OpenAI client defined in `runner.py`.

Passing a function to another module does not change the global namespace belonging to that function.

This is why `format_answer()` can communicate with the LLM even though the loop itself only receives the MCP client.

---

# Part 2 — Practical Jupyter Notebook example using your original functions

## 9. Verify function passing using the actual project implementation

In this example, we will reuse your original:

- `planner()`
- `execute_action()`
- `execute_tool()`
- `format_answer()`
- `run_agent_loop()`
- All six state management functions.

We will simulate only the external LLM responses and MCP communication.

Your original Python files do not need to be modified.

### Notebook Cell 1 — Import original project modules

```python
import planner as planner_module

import runner as runner_module

from executor import execute_action

from loop import run_agent_loop

from types import SimpleNamespace

from unittest.mock import patch

from pprint import pprint
```

Run this notebook inside your original project environment, with the required packages and `.env` configuration available.

Importing `runner.py` will not automatically execute its `main()` function because of its `if __name__ == "__main__":` condition.

### Notebook Cell 2 — Create simulated LLM responses

```python
responses = iter(
    [
        "roll_dice",
        "FINISH",
        "You rolled a 4."
    ]
)


def mock_create(model, messages):

    return SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(
                    content=next(responses)
                )
            )
        ]
    )


mock_llm = SimpleNamespace(
    chat=SimpleNamespace(
        completions=SimpleNamespace(
            create=mock_create
        )
    )
)
```

We have already studied this Python testing pattern in Exercise 14 of Phase 3.

The three responses represent:

| LLM call | Function making the call | Simulated response |
|---:|---|---|
| 1 | `planner()` | `"roll_dice"` |
| 2 | `planner()` | `"FINISH"` |
| 3 | `format_answer()` | `"You rolled a 4."` |

### Notebook Cell 3 — Create a simulated MCP client

```python
class MockMCPClient:

    async def call_tool(self, tool_name, arguments):

        print("MCP tool called:", tool_name)

        return SimpleNamespace(
            content=[
                SimpleNamespace(
                    text="4"
                )
            ]
        )


client = MockMCPClient()
```

Our simulated MCP client returns the nested object expected by your original executor.

The original executor will still execute:

```python
result.content[0].text
```

and extract:

```python
"4"
```

### Notebook Cell 4 — Create the available tool collection

```python
tools = [
    SimpleNamespace(
        name="roll_dice",
        description="Roll a six-sided dice."
    )
]

user_request = "Roll a dice."
```

### Notebook Cell 5 — Execute the original agent loop

```python
with patch.object(
    planner_module,
    "client",
    mock_llm
), patch.object(
    runner_module,
    "client",
    mock_llm
):

    state = await run_agent_loop(
        user_request,
        planner_module.planner,
        execute_action,
        runner_module.format_answer,
        tools,
        client
    )


pprint(state, sort_dicts=False)
```

This is essentially the same function call used inside your original `runner.py`.

Notice that we are explicitly identifying the modules from which the supplied functions originate.

```python
planner_module.planner
```

and:

```python
runner_module.format_answer
```

This makes the function-passing relationship particularly easy to understand.

### Expected output

```text
Planner Selected: roll_dice
MCP tool called: roll_dice
Planner Selected: FINISH
```

Returned state, formatted for readability:

```python
{
    'user_request': 'Roll a dice.',
    'current_step': 1,
    'max_steps': 5,
    'actions': ['roll_dice'],
    'observations': [
        {
            'step': 0,
            'action': 'roll_dice',
            'observation': '4'
        }
    ],
    'finished': True,
    'final_answer': 'You rolled a 4.'
}
```

To repeat the experiment, recreate the `responses` iterator by rerunning Cell 2 before Cell 5.

---

## 10. Interactive execution workflow of the original functions

### Trace the function calls

#### Stage 1 / 9

**runner.py**

```python
run_agent_loop(user_request, planner, execute_action, format_answer, tools, client)
```

Supplies function references and data to the execution engine.

#### Stage 2 / 9

**loop.py → state.py**

```python
state = create_state(user_request)
```

Initializes the working memory.

Current state fields

```python
current_step = 0
actions = []
finished = False
```

#### Stage 3 / 9

**loop.py → planner.py**

```python
action = planner(state, tools)
```

Executes the supplied planner function. It returns roll_dice.

Current state fields

```python
current_step = 0
actions = []
finished = False
```

#### Stage 4 / 9

**loop.py → executor.py → mcp_client.py**

```python
observation = await execute_action(action, client)
```

Executes the supplied asynchronous function and receives the observation "4".

Current state fields

```python
current_step = 0
actions = []
finished = False
```

#### Stage 5 / 9

**loop.py → state.py**

```text
add_action(); record_observation(); next_step()
```

Records the completed action and its result.

Current state fields

```python
current_step = 1
actions = ["roll_dice"]
finished = False
```

#### Stage 6 / 9

**loop.py → planner.py**

```python
action = planner(state, tools)
```

The planner receives updated execution history and returns FINISH.

Current state fields

```python
current_step = 1
actions = ["roll_dice"]
finished = False
```

#### Stage 7 / 9

**loop.py → runner.py**

```python
answer = format_answer(state)
```

Executes the supplied answer formatter without importing runner.py.

Current state fields

```python
current_step = 1
actions = ["roll_dice"]
finished = False
```

#### Stage 8 / 9

**loop.py → state.py**

```python
finish(state, answer)
```

Stores the final answer and sets finished to True.

Current state fields

```python
current_step = 1
actions = ["roll_dice"]
finished = True
```

#### Stage 9 / 9

**loop.py → runner.py**

```text
break → return state
```

Returns the complete state to the original caller.

Current state fields

```python
current_step = 1
actions = ["roll_dice"]
finished = True
```

Simulated results following the original project execution logic.

---

## 11. All original functions involved in this architectural concept

| File | Function | How it connects |
|---|---|---|
| `runner.py` | `main()` | Supplies dependencies to the execution engine |
| `runner.py` | `format_answer()` | Passed as a function argument |
| `planner.py` | `planner()` | Passed as a function argument |
| `planner.py` | `build_tool_descriptions()` | Called internally by the planner |
| `executor.py` | `execute_action()` | Passed as a function argument |
| `loop.py` | `run_agent_loop()` | Receives and executes the supplied functions |
| `mcp_client.py` | `connect()` | Returns the MCP client |
| `mcp_client.py` | `discover_tools()` | Returns available tool objects |
| `mcp_client.py` | `execute_tool()` | Called internally by the executor |
| `mcp_client.py` | `disconnect()` | Closes the connection after execution |
| `server.py` | `roll_dice()` | Performs the example tool operation |
| `server.py` | `current_time()` | Provides another available capability |
| `server.py` | `generate_password()` | Provides another available capability |
| `state.py` | `create_state()` | Initializes execution information |
| `state.py` | `can_continue()` | Controls execution limits |
| `state.py` | `add_action()` | Records the selected action |
| `state.py` | `record_observation()` | Records the tool result |
| `state.py` | `next_step()` | Increments execution progress |
| `state.py` | `finish()` | Finalizes the state |

### Important distinction

Not all these functions are passed as arguments.

Some are imported directly, some are passed as references, some are called internally by other functions, and the server tools are invoked remotely through MCP.

The three directly injected functions are:

```python
planner

execute_action

format_answer
```

---

## 12. Relationship with first-class functions, higher-order functions and dependency injection

These three concepts are related but have different meanings.

| Python concept | Application in your original project |
|---|---|
| First-class functions | Python allows `planner`, `execute_action`, and `format_answer` to be treated as objects |
| Function reference | Passing `planner` instead of calling `planner()` |
| Higher-order function | `run_agent_loop()` receives other functions as arguments |
| Dependency injection | `runner.py` supplies the required functions and objects from outside the execution engine |
| Loose coupling | `loop.py` does not need direct imports of the concrete planner, executor, or answer formatter |
| Circular import avoidance | `loop.py` receives `format_answer()` without importing `runner.py` |

These are fundamental software architecture concepts, not concepts specific to Agentic AI.

However, they become particularly valuable when building modular Agentic AI applications.

---

## 13. Relationship with LangGraph

You have already encountered the same function-passing principle in Phase 4.

```python
builder.add_node(
    "planner_node",
    planner_node
)
```

Notice that we pass:

```python
planner_node
```

rather than:

```python
planner_node()
```

Similarly:

```python
builder.add_conditional_edges(
    "planner_node",
    route_after_planner
)
```

The graph receives a reference to the routing function.

It decides when that function needs to execute.

| Your custom Python agent | LangGraph |
|---|---|
| Passes `planner` to the execution engine | Registers a planner node function |
| Passes `execute_action` | Registers a tool execution node |
| Passes `format_answer` | Registers an answer generation node |
| Loop controls function calls | Graph runtime controls node calls |
| Python conditions control execution paths | Conditional edges control destinations |
| `while` loop repeats execution | Cyclic edges repeat node execution |

The exact framework interfaces differ, but the underlying Python principle of passing callable functions is the same.

---

## 14. Programmatic verification

I reopened your original project files and executed their actual function definitions with simulated external dependencies.

| Verification | Result |
|---|---|
| Original planner function execution | Passed |
| Original execution loop | Passed |
| Original executor function | Passed |
| Original `execute_tool()` function | Passed |
| Original `format_answer()` function | Passed |
| State updates | Passed |
| Final answer generation | Passed |
| Execution counter equals 1 | Passed |
| Final completion flag is `True` | Passed |

For verification, I loaded the original function definitions while bypassing external SDK initialization and supplied simulated client objects. No live MCP server or LLM API was called. The notebook example uses normal module imports, so it requires your existing project environment.

Your original files remain unchanged.

---

# 15. Final fundamental concept to remember

There are two different types of relationships in your application.

### Import relationship

```text
runner.py
    │
    ▼
loop.py
    │
    ▼
state.py
```

No circular import between runner and loop.

### Runtime function calls

```text
runner.py
    │
    ▼
loop.py
    │
    ▼
runner.py
format_answer()
```

Calls the function received as an argument.

Calling a function defined in another module does not necessarily require importing that module directly, provided a reference to the function has already been supplied.

**Your `runner.py` knows which functions should be used, whereas your `loop.py` knows when those functions should be executed.**

This separation of responsibilities is what makes your execution engine modular, reusable, testable, and independent of concrete planner and executor implementations.
---
---
---
---
---
---

---

## 7. Direct imports vs. runtime dependencies

This distinction will help you understand larger Python projects.

A direct import means that one Python module explicitly imports something from another module.

A runtime dependency means that a component needs another function or object while executing, even if it does not import that component directly.

### Direct import relationships

```text
runner.py
│
├── imports connect, disconnect, discover_tools
│   └── mcp_client.py
│
├── imports planner
│   └── planner.py
│
├── imports execute_action
│   └── executor.py
│       └── imports execute_tool from mcp_client.py
│
└── imports run_agent_loop
    └── loop.py
        └── imports six functions from state.py
```

### Runtime relationships

```text
run_agent_loop()
│
├── Calls planner()
│   └── Provided by runner.py
│
├── Calls execute_action()
│   └── Provided by runner.py
│
├── Calls format_answer()
│   └── Provided by runner.py
│
└── Calls state management functions
    └── Imported directly from state.py
```

| Relationship | Direct import? | Used during execution? |
|---|---|---|
| `loop.py` → `state.py` | Yes | Yes |
| `loop.py` → `planner.py` | No | Yes |
| `loop.py` → `executor.py` | No | Yes |
| `loop.py` → `runner.py` formatter | No | Yes |
| `loop.py` → MCP client object | No | Yes |
| `loop.py` → `server.py` | No | Indirectly, through the executor and MCP client |

This is why simply looking at the imports at the beginning of a Python file does not always reveal its complete runtime relationships.

---

# Part 3 — Detailed workflow of `loop.py`

## 8. Step 1 — Creating the agent's initial state

```python
state = create_state(user_request)
```

Before the agent can start planning, it needs a place to store its execution information.

Suppose `runner.py` supplies:

```python
user_request = "Roll a dice and tell me the current time."
```

The loop calls the imported function:

```python
create_state(user_request)
```

Inside `state.py`, this function creates and returns a dictionary.

The returned dictionary is assigned to the local variable `state` inside `loop.py`.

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

### Why is state created before the loop?

Because all subsequent iterations need to work with the same execution history.

```text
Create state once
       │
       ▼
Iteration 1 ──► Update state
       │
       ▼
Iteration 2 ──► Update same state
       │
       ▼
Iteration 3 ──► Read accumulated state
       │
       ▼
Return final state
```

Imagine an incorrect implementation where we created a new state dictionary inside every iteration.

```python
# Incorrect conceptual implementation

while can_continue(state):

    state = create_state(user_request)

    action = planner(state, tools)
```

Every iteration would reset the action history, observations, and execution counter.

The planner would repeatedly receive an empty execution history.

This would undermine observation-based planning and could prevent the execution counter from providing an effective termination limit.

**Your original implementation correctly creates the state only once, before the execution loop begins.**

---

## 9. Step 2 — Checking whether the agent can continue

```python
while can_continue(state):
```

We will not repeat the basic theory of `while` loops.

Our focus is understanding the relationship between `loop.py` and `state.py`.

The imported function is:

```python
def can_continue(state):

    return (
        not state["finished"]
        and state["current_step"] < state["max_steps"]
    )
```

The loop delegates its continuation decision to this function.

### Two conditions must be satisfied

| Condition | Meaning |
|---|---|
| `not state["finished"]` | The agent has not been marked as finished |
| `state["current_step"] < state["max_steps"]` | The execution budget has not been exhausted |

### Internal execution table

| Current step | Maximum steps | Finished | `can_continue()` |
|---:|---:|---|---|
| 0 | 5 | `False` | `True` |
| 1 | 5 | `False` | `True` |
| 4 | 5 | `False` | `True` |
| 5 | 5 | `False` | `False` |
| 2 | 5 | `True` | `False` |
| 0 | 5 | `True` | `False` |

### Interactive continuation-condition explorer

**Understand can_continue(state)**

Static Markdown equivalent: `current_step` and `max_steps` can each range from 0 to 10; `finished` can be True or False.

| current_step | max_steps | finished | `not state["finished"]` | `current_step < max_steps` | `can_continue(state)` |
|---:|---:|---|---|---|---|
| 2 (default) | 5 (default) | False (default) | True | True | True |
| 5 | 5 | False | True | False | False |
| 2 | 5 | True | False | Not evaluated | False |
| 0 | 0 | False | True | False | False |

- True: The planner can be called for another iteration.
- False, finished: The agent is already marked as finished.
- False, budget exhausted: The execution budget has been exhausted.

### Important architectural distinction

The planner determines:

```text
What action should be performed?
```

The continuation condition determines:

```text
Is the agent permitted to perform another iteration?
```

The planner and the execution controller have different responsibilities.

For example, an LLM may repeatedly select a tool without ever returning `FINISH`.

Your Python execution budget can still prevent the agent from running indefinitely, provided the iterations themselves complete.

This is an important example of deterministic Python controlling an LLM-based application.

---

## 10. Step 3 — Calling the planner with the current state

```python
action = planner(state, tools)
```

This is the connection between `loop.py` and `planner.py`.

The loop provides two arguments:

```python
state
```

and:

```python
tools
```

Recall the complete planner workflow from Phase 3.

```text
planner.py
│
├── build_tool_descriptions(tools)
│
├── Generate dynamic prompt containing:
│   ├── state["user_request"]
│   ├── state["actions"]
│   ├── state["observations"]
│   └── Available tool descriptions
│
├── Send prompt to LLM
│
├── Extract response.choices[0].message.content
│
├── Apply .strip()
│
└── Return selected action
```

The returned string is assigned to:

```python
action
```

inside `loop.py`.

### First planner call

```python
state["actions"] = []

state["observations"] = []
```

A possible planner response is:

```python
"roll_dice"
```

### Second planner call

After executing the first tool, the loop supplies an updated state.

```python
state["actions"] = ["roll_dice"]

state["observations"] = [
    {
        "step": 0,
        "action": "roll_dice",
        "observation": "4"
    }
]
```

A possible planner response is:

```python
"current_time"
```

Notice that the function call has not changed.

```python
action = planner(state, tools)
```

However, its input has changed because the previous execution result has been recorded.

### Why is the planner inside the loop?

If the planner were called only once before the loop, the agent would not automatically obtain a new decision after each tool execution.

By placing the planner inside the loop, your application repeatedly asks the LLM what should happen next using updated information.

```text
Call Planner
      │
      ▼
Execute Selected Action
      │
      ▼
Update State
      │
      ▼
Call Planner Again
      │
      ▼
Make New Decision
```

This is the central mechanism behind **observation-based replanning**.

---

## 11. Step 4 — Displaying the selected action

```python
print("Planner Selected:", action)
```

This statement displays the decision returned by the planner.

For example:

```text
Planner Selected: roll_dice
```

On the next iteration:

```text
Planner Selected: current_time
```

Finally:

```text
Planner Selected: FINISH
```

This is useful for debugging the execution sequence.

It does not update the state, execute any tool, or influence the model's decision.

An important distinction is that seeing:

```text
Planner Selected: roll_dice
```

does not prove that the dice tool was successfully executed.

The print statement occurs before the executor is called.

If the executor fails afterward, the selected action will still have been printed.

---

## 12. Step 5 — Understanding the completion branch

```python
if action == "FINISH":

    answer = format_answer(state)

    finish(state, answer)

    break
```

This section connects three different responsibilities.

| Expression | Responsible component |
|---|---|
| `action == "FINISH"` | Execution controller in `loop.py` |
| `format_answer(state)` | Answer-generation function from `runner.py` |
| `finish(state, answer)` | State management function from `state.py` |
| `break` | Python execution control |

### Part A — Recognizing the termination signal

```python
if action == "FINISH":
```

The planner returns a string.

Python checks whether that string exactly matches `"FINISH"`.

If it matches, the execution loop does not call another MCP tool.

### Part B — Generating the final answer

```python
answer = format_answer(state)
```

The function `format_answer()` was passed into `run_agent_loop()` from `runner.py`.

Recall that the runner constructs another dynamic prompt using:

```python
state["user_request"]

state["actions"]

state["observations"]
```

It sends this information to the LLM with instructions to generate a natural answer for the user.

### Important distinction — Two different LLM responsibilities

| Planner LLM call | Final answer LLM call |
|---|---|
| Decides what to do next | Explains the completed results to the user |
| Uses available tool descriptions | Uses recorded execution history |
| Returns a tool name or `FINISH` | Returns a natural-language answer |
| Called during each planning iteration | Called when the completion branch is reached |
| Defined in `planner.py` | Defined in `runner.py` |

Suppose the state contains two observations.

```python
[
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
]
```

A possible final LLM-generated answer is:

```text
You rolled a 4. The current date and time is
13-12-2026 10:35:00.
```

The time and answer above are illustrative, not live results.

### Part C — Marking the state as finished

```python
finish(state, answer)
```

This calls the function imported from `state.py`.

```python
def finish(state, answer):

    state["final_answer"] = answer

    state["finished"] = True
```

Before the function call:

```python
state["finished"] = False

state["final_answer"] = ""
```

After the function call:

```python
state["finished"] = True

state["final_answer"] = (
    "You rolled a 4. The current date and time is "
    "13-12-2026 10:35:00."
)
```

### Part D — Exiting the loop

```python
break
```

The `break` statement immediately exits the `while` loop.

This means Python skips the remaining tool execution and state-update statements for that iteration.

It proceeds to:

```python
return state
```

### Completion-branch mental diagram

```text
planner(state, tools)
         │
         ▼
Return "FINISH"
         │
         ▼
if action == "FINISH"
         │
        True
         │
         ▼
format_answer(state)
         │
         ▼
Receive final answer
         │
         ▼
finish(state, answer)
         │
         ├── final_answer = answer
         └── finished = True
         │
         ▼
       break
         │
         ▼
     return state
```

### Why are both `finish()` and `break` important?

They perform different operations.

| Expression | Responsibility |
|---|---|
| `finish(state, answer)` | Updates the agent's data |
| `break` | Immediately stops the current loop |

Setting `finished` to `True` would cause the next continuation check to return `False`.

However, in your current code, without `break`, Python would continue executing the remaining statements inside the current iteration and attempt to execute `"FINISH"` as a tool.

The `break` prevents that from happening.

This is why understanding the execution workflow is more important than simply memorizing the syntax.

---

## 13. Step 6 — Executing the selected action

```python
observation = await execute_action(
    action,
    client
)
```

If the planner does not return `FINISH`, Python reaches the execution branch.

This is where `loop.py` connects with `executor.py`.

Recall the original executor:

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

We have already studied this function thoroughly in Phase 2.

Our focus now is understanding the information flow.

### Complete tool execution workflow

```text
loop.py
    action = "roll_dice"
    Receives the planning decision.
        │
        ▼
executor.py
    execute_action(action, client)
    Requests MCP tool execution.
        │
        ▼
mcp_client.py
    client.call_tool("roll_dice", {})
    Communicates with the MCP server.
        │
        ▼
server.py
    roll_dice()
    Executes the actual operation. Example result: 4.
        │
        ▼
mcp_client.py
    CallToolResult(...)
    Receives and returns the structured MCP result.
        │
        ▼
executor.py
    result.content[0].text
    Extracts the text representation.
        │
        ▼
loop.py
    observation = "4"
    Receives the processed observation.
```

### Brief relationship with `async` and `await`

The execution loop uses:

```python
await execute_action(action, client)
```

because the MCP tool execution is asynchronous.

The current coroutine waits for the observation to become available before continuing.

Your current agent performs sequential tool execution using asynchronous MCP communication.

It does not start the next planning iteration before receiving and recording the current observation.

Also remember that your original planner and final answer formatter use synchronous LLM clients. Defining the outer loop as `async` does not automatically make those synchronous calls non-blocking.

---

## 14. Step 7 — Connecting tool execution with state management

This section is responsible for remembering what happened.

```python
add_action(
    state,
    action
)

record_observation(
    state,
    action,
    observation
)

next_step(state)
```

These functions are imported directly from `state.py`.

Suppose:

```python
action = "roll_dice"

observation = "4"
```

### Initial state before recording the result

```python
{
    "current_step": 0,
    "actions": [],
    "observations": [],
    "finished": False,
    "final_answer": ""
}
```

Only the relevant state fields are displayed here.

### Operation 1 — Record the action

```python
add_action(
    state,
    action
)
```

This internally performs:

```python
state["actions"].append(action)
```

The action history becomes:

```python
["roll_dice"]
```

### Operation 2 — Record the observation

```python
record_observation(
    state,
    action,
    observation
)
```

This internally performs:

```python
state["observations"].append(
    {
        "step": state["current_step"],
        "action": action,
        "observation": observation
    }
)
```

The observations list becomes:

```python
[
    {
        "step": 0,
        "action": "roll_dice",
        "observation": "4"
    }
]
```

### Operation 3 — Increase the execution counter

```python
next_step(state)
```

This internally performs:

```python
state["current_step"] += 1
```

The execution counter becomes:

```python
1
```

### Complete state transition table

| Operation | Current step | Actions | Observations |
|---|---:|---|---|
| Before recording | 0 | `[]` | `[]` |
| `add_action()` | 0 | `["roll_dice"]` | `[]` |
| `record_observation()` | 0 | `["roll_dice"]` | Dice result recorded at step 0 |
| `next_step()` | 1 | `["roll_dice"]` | Dice result recorded at step 0 |

### Why is this particular order important?

Notice that we record the observation before increasing the current step.

```python
record_observation(state, action, observation)

next_step(state)
```

Therefore, the first observation is associated with step `0`.

If we reversed the order:

```python
next_step(state)

record_observation(state, action, observation)
```

the first observation would instead be associated with step `1`.

Both numbering conventions are possible in a different design, but your original implementation uses zero-based observation steps.

### Why are there no assignment operators?

Notice that your loop uses:

```python
add_action(state, action)
```

rather than:

```python
state = add_action(state, action)
```

Your state management functions modify the supplied dictionary or its nested lists in place.

They do not return a replacement state dictionary.

In fact, writing:

```python
state = add_action(state, action)
```

would replace the local `state` variable with `None`, because `add_action()` has no explicit return statement.

This is an important relationship between Python's mutable objects and your application architecture.

### Mental model of shared state

```text
                  state dictionary
                         │
      ┌──────────────────┼──────────────────┐
      │                  │                  │
      ▼                  ▼                  ▼
  planner()        State functions    format_answer()
      │                  │                  │
   Reads              Modifies            Reads
   history             history            history
```

During an agent run, the same dictionary carries information between these components.

The executor itself does not modify this dictionary. It returns an observation, and the loop determines how that observation is recorded.

---

## 15. Step 8 — Returning the complete state to `runner.py`

```python
return state
```

This is the final statement inside `run_agent_loop()`.

Notice that it is located outside the `while` loop.

It executes when the loop exits normally, whether because the planner returned `FINISH` or because `can_continue(state)` became `False`.

It does not execute if an unhandled exception interrupts the function.

### Relationship with `runner.py`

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

The returned dictionary is assigned to the local variable `state` inside `runner.py`.

The runner then executes:

```python
print()
print("Final Answer:")
print(state["final_answer"])

await disconnect(client)
```

### Why return the entire dictionary rather than only the final answer?

Because the complete dictionary contains additional execution information.

| Returned field | Possible use |
|---|---|
| `user_request` | Identify the original objective |
| `current_step` | Inspect how many executions were recorded |
| `max_steps` | Inspect the execution budget |
| `actions` | Analyze the completed action history |
| `observations` | Inspect tool results |
| `finished` | Check whether explicit completion occurred |
| `final_answer` | Display the generated answer |

Although your current runner only prints `final_answer`, returning the complete state makes debugging, testing, and future application development much easier.

### Complete function lifecycle

```text
runner.py
    │
    │ await run_agent_loop(...)
    ▼
loop.py
    │
    ├── Create state
    ├── Repeatedly plan
    ├── Execute tools
    ├── Update state
    ├── Generate final answer if FINISH is selected
    └── return state
    │
    ▼
runner.py
    │
    ├── Print state["final_answer"]
    └── Disconnect MCP client
```

---

# Part 4 — Multiple agent execution scenarios

## 16. Understanding how the agent behaves under different conditions

According to our approved teaching plan, we will study eight execution scenarios.

| Scenario | Learning objective |
|---:|---|
| 1 | Single-tool execution |
| 2 | Two-tool execution |
| 3 | Three-tool execution |
| 4 | Immediate `FINISH` |
| 5 | Maximum execution steps reached |
| 6 | Invalid tool selection |
| 7 | Repeated action selection |
| 8 | Empty tool observation |

Rather than rewriting the execution engine for every scenario, we will use your original `run_agent_loop()` function and supply different simulated planners.

This will demonstrate the architectural benefit of passing functions as arguments.

---

## 17. Preparing your Jupyter Notebook

### Recommended folder structure

```text
Agentic_AI_Loop/
│
├── server.py
├── mcp_client.py
├── executor.py
├── state.py
├── planner.py
├── loop.py
├── runner.py
├── .env
│
└── phase_4_loop_practice.ipynb
```

We will import the actual `loop.py` and indirectly use your original `state.py`.

However, we will temporarily simulate the planner, executor, and final answer formatter.

This allows us to concentrate on the execution workflow without spending API credits or connecting to a live MCP server.

### Notebook Cell 1 — Import the original execution engine

```python
from loop import run_agent_loop

from state import can_continue

from pprint import pprint
```

The first import gives us access to your complete original execution engine.

Because `loop.py` already imports its required functions from `state.py`, we do not need to import all six state functions again.

### Notebook Cell 2 — Prepare simulated tool results

```python
RESULTS = {
    "roll_dice": "4",
    "current_time": "13-12-2026 10:35:00",
    "generate_password": "DEMO_ONLY_12"
}
```

These are predefined teaching values.

The password is only a demonstration string and should not be used as an actual password.

### Notebook Cell 3 — Build a reusable execution testing function

```python
async def run_scenario(
    sequence,
    overrides=None
):

    decisions = iter(sequence)

    planner_calls = []

    formatter_calls = []

    results = {
        **RESULTS,
        **(overrides or {})
    }


    def mock_planner(state, tools):

        planner_calls.append(
            (
                state["current_step"],
                list(state["actions"])
            )
        )

        return next(decisions)


    async def mock_executor(action, client):

        if action not in results:

            raise ValueError(
                f"Unknown tool: {action}"
            )

        return results[action]


    def mock_formatter(state):

        formatter_calls.append(True)

        answer = " | ".join(
            item["observation"]
            for item in state["observations"]
        )

        return answer or "No tool result."


    state = await run_agent_loop(
        "Demo",
        mock_planner,
        mock_executor,
        mock_formatter,
        list(RESULTS),
        None
    )

    return state, planner_calls, formatter_calls
```

This is the most important notebook setup for our execution scenarios.

It does not replace the original agent loop. It supplies alternative dependencies to that loop.

### Understanding the important Python logic

#### Part A — Simulate sequential planner decisions

```python
decisions = iter(sequence)
```

Recall our iterator exercises from Phase 3.

Suppose:

```python
sequence = [
    "roll_dice",
    "current_time",
    "FINISH"
]
```

Every call to:

```python
next(decisions)
```

returns the next predefined action.

#### Part B — Track planner calls

```python
planner_calls = []
```

Creates a list for storing information about every planner invocation.

Inside the simulated planner:

```python
planner_calls.append(
    (
        state["current_step"],
        list(state["actions"])
    )
)
```

Each entry records two things:

- The current execution step.
- A copy of the current action history.

We use:

```python
list(state["actions"])
```

to create a separate snapshot of the action list.

Without this copy, the recorded entries could reference the same mutable list, which continues changing during execution.

#### Part C — Allow different tool observations

```python
results = {
    **RESULTS,
    **(overrides or {})
}
```

The `**` operator unpacks dictionary entries.

For example:

```python
original = {
    "roll_dice": "4",
    "current_time": "10:35:00"
}

updated = {
    **original,
    **{"roll_dice": ""}
}

print(updated)
```

Expected output:

```python
{'roll_dice': '', 'current_time': '10:35:00'}
```

When two dictionaries contain the same key, the later value replaces the earlier value.

This will allow us to simulate an empty observation without changing the original `RESULTS` dictionary.

#### Part D — Simulate the executor

```python
async def mock_executor(action, client):

    if action not in results:

        raise ValueError(
            f"Unknown tool: {action}"
        )

    return results[action]
```

The original loop expects an asynchronous execution function.

Our simulated executor satisfies that interface and returns a predefined observation.

If an unknown tool is selected, it raises an exception.

#### Part E — Simulate the final answer formatter

```python
def mock_formatter(state):

    formatter_calls.append(True)

    answer = " | ".join(
        item["observation"]
        for item in state["observations"]
    )

    return answer or "No tool result."
```

This formatter retrieves every observation and joins the values into a single string.

For example:

```python
" | ".join(["4", "10:35:00"])
```

returns:

```text
4 | 10:35:00
```

The `or` expression provides a fallback when the joined string is empty.

This is a deterministic formatter for testing, not your original LLM-based formatter.

#### Part F — Execute your original agent loop

```python
state = await run_agent_loop(
    "Demo",
    mock_planner,
    mock_executor,
    mock_formatter,
    list(RESULTS),
    None
)
```

Notice that we are passing three different functions into the original execution engine.

The `None` value acts as a placeholder for the MCP client because our simulated executor does not communicate with a server.

The supplied mock tool collection contains tool names rather than real MCP tool objects because our simulated planner does not inspect their attributes.

### Complete mental diagram of our testing architecture

```text
run_scenario()
      │
      ├── mock_planner
      ├── mock_executor
      ├── mock_formatter
      ├── Simulated tool collection
      └── Placeholder client
                   │
                   ▼
          Original run_agent_loop()
                   │
                   ▼
          Original state.py functions
                   │
                   ▼
          Returned state dictionary
```

We have preserved the original execution controller while replacing its external dependencies.

---

## 18. Scenario 1 — Single-tool execution

Suppose the user requests:

```text
Roll a dice.
```

The simulated planner selects the dice tool and then returns `FINISH`.

### Notebook Cell 4

```python
state, planner_calls, formatter_calls = (
    await run_scenario(
        [
            "roll_dice",
            "FINISH"
        ]
    )
)

pprint(state, sort_dicts=False)

print("Planner Calls:", len(planner_calls))

print("Formatter Calls:", len(formatter_calls))
```

### Expected output

```text
Planner Selected: roll_dice
Planner Selected: FINISH
```

Returned state, formatted for readability:

```python
{
    "user_request": "Demo",
    "current_step": 1,
    "max_steps": 5,
    "actions": ["roll_dice"],
    "observations": [
        {
            "step": 0,
            "action": "roll_dice",
            "observation": "4"
        }
    ],
    "finished": True,
    "final_answer": "4"
}
```

```text
Planner Calls: 2
Formatter Calls: 1
```

Our reusable testing function uses `"Demo"` as the stored user request. The actual user request above explains the scenario being simulated.

### State transition table

| Stage | Step | Actions | Observations | Finished | Final answer |
|---|---:|---|---|---|---|
| Initial | 0 | None | None | False | `""` |
| Tool executed | 1 | Dice | `"4"` | False | `""` |
| FINISH handled | 1 | Dice | `"4"` | True | `"4"` |

### Mental diagram

```text
Planner Call 1
      ↓
roll_dice
      ↓
Executor returns "4"
      ↓
Record action and observation
      ↓
current_step = 1
      ↓
Planner Call 2
      ↓
FINISH
      ↓
Generate answer
      ↓
Return state
```

Notice that there are two planner calls but only one recorded tool execution.

---

## 19. Scenario 2 — Two-tool execution

Suppose the user requests:

```text
Roll a dice and tell me the current time.
```

### Notebook Cell 5

```python
state, planner_calls, formatter_calls = (
    await run_scenario(
        [
            "roll_dice",
            "current_time",
            "FINISH"
        ]
    )
)

pprint(state, sort_dicts=False)

print("Planner History:", planner_calls)
```

### Expected output

```text
Planner Selected: roll_dice
Planner Selected: current_time
Planner Selected: FINISH
```

Returned state:

```python
{
    "user_request": "Demo",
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
    "final_answer": "4 | 13-12-2026 10:35:00"
}
```

Planner history:

```python
[
    (0, []),
    (1, ["roll_dice"]),
    (2, ["roll_dice", "current_time"])
]
```

### Understanding the planner history

This history demonstrates exactly what information is available to the planner before each decision.

| Planner call | Step | Actions visible to planner | Returned action |
|---:|---:|---|---|
| 1 | 0 | `[]` | `roll_dice` |
| 2 | 1 | `["roll_dice"]` | `current_time` |
| 3 | 2 | Both tools | `FINISH` |

### State transition table

For readability, `T` represents `"13-12-2026 10:35:00"`.

| Stage | Step | Actions | Observations | Finished | Final answer |
|---|---:|---|---|---|---|
| Initial | 0 | None | None | False | `""` |
| First tool | 1 | Dice | `"4"` | False | `""` |
| Second tool | 2 | Dice, time | `"4"`, T | False | `""` |
| Completion | 2 | Dice, time | `"4"`, T | True | `"4"` joined with T |

### Interactive two-tool agent workflow simulator

**Complete loop.py execution**

#### Stage 1 of 7 — Initialize state

runner.py calls run_agent_loop(). The loop creates the initial state using state.py.

- Current step: 0
- Finished: False
- Current selected action: `Not selected`

Current state — Python-style representation

```python
{
    "user_request": "Demo",
    "current_step": 0,
    "max_steps": 5,
    "actions": [],
    "observations": [],
    "finished": False,
    "final_answer": ""
}
```

`can_continue(state)` — **True**

#### Stage 2 of 7 — First planner call

planner.py receives an empty action and observation history.

- Current step: 0
- Finished: False
- Current selected action: `roll_dice`

Current state — Python-style representation

```python
{
    "user_request": "Demo",
    "current_step": 0,
    "max_steps": 5,
    "actions": [],
    "observations": [],
    "finished": False,
    "final_answer": ""
}
```

`can_continue(state)` — **True**

#### Stage 3 of 7 — First tool completed

executor.py returns the dice result. loop.py records it using state.py and increments the counter.

- Current step: 1
- Finished: False
- Current selected action: `roll_dice`

Current state — Python-style representation

```python
{
    "user_request": "Demo",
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

`can_continue(state)` — **True**

#### Stage 4 of 7 — Second planner call

planner.py receives the updated state containing the dice observation.

- Current step: 1
- Finished: False
- Current selected action: `current_time`

Current state — Python-style representation

```python
{
    "user_request": "Demo",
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

`can_continue(state)` — **True**

#### Stage 5 of 7 — Second tool completed

The time observation is recorded and the step counter increases.

- Current step: 2
- Finished: False
- Current selected action: `current_time`

Current state — Python-style representation

```python
{
    "user_request": "Demo",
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

`can_continue(state)` — **True**

#### Stage 6 of 7 — Third planner call

The planner returns the completion signal. The state has not been finalized yet.

- Current step: 2
- Finished: False
- Current selected action: `FINISH`

Current state — Python-style representation

```python
{
    "user_request": "Demo",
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

`can_continue(state)` — **True**

#### Stage 7 of 7 — Final state returned

format_answer() generates the answer, finish() updates the state, break exits the loop, and the state is returned to runner.py.

- Current step: 2
- Finished: True
- Current selected action: `FINISH`

Current state — Python-style representation

```python
{
    "user_request": "Demo",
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
    "final_answer": "4 | 13-12-2026 10:35:00"
}
```

`can_continue(state)` — **False**

**Final Answer**

```text
4 | 13-12-2026 10:35:00
```

All decisions and tool results are simulated. The state transitions follow your original Python implementation.

This scenario is particularly important because it demonstrates the full agentic feedback cycle.

---

## 20. Scenario 3 — Three-tool execution

Suppose the user requests the dice result, current time, and a generated password.

### Notebook Cell 6

```python
state, planner_calls, formatter_calls = (
    await run_scenario(
        [
            "roll_dice",
            "current_time",
            "generate_password",
            "FINISH"
        ]
    )
)

print("Current Step:", state["current_step"])

print("Actions:", state["actions"])

print("Finished:", state["finished"])

print("Final Answer:", state["final_answer"])

print("Planner Calls:", len(planner_calls))
```

### Expected output

```text
Planner Selected: roll_dice
Planner Selected: current_time
Planner Selected: generate_password
Planner Selected: FINISH
Current Step: 3
Actions: ['roll_dice', 'current_time', 'generate_password']
Finished: True
Final Answer: 4 | 13-12-2026 10:35:00 | DEMO_ONLY_12
Planner Calls: 4
```

### State transition table

Here, D represents dice, T represents time, and P represents the demonstration password.

| Stage | Step | Actions | Observations | Finished | Final answer |
|---|---:|---|---|---|---|
| Initial | 0 | None | None | False | Empty |
| First execution | 1 | D | Dice result | False | Empty |
| Second execution | 2 | D, T | Dice and time | False | Empty |
| Third execution | 3 | D, T, P | All three results | False | Empty |
| FINISH handled | 3 | D, T, P | All three results | True | Combined results |

### Mental diagram

```text
Planner → Dice → Update State
             ↓
Planner → Time → Update State
             ↓
Planner → Password → Update State
             ↓
Planner → FINISH → Final Answer → END
```

### Important observation

We have used the same original `run_agent_loop()` function for one, two, and three tool operations.

We did not rewrite the execution logic for any of these scenarios.

This is what makes the execution architecture reusable.

---

## 21. Scenario 4 — Planner returns `FINISH` immediately

An agent does not necessarily need to execute a tool for every request.

For example, a planner might decide that no external operation is required.

### Notebook Cell 7

```python
state, planner_calls, formatter_calls = (
    await run_scenario(
        [
            "FINISH"
        ]
    )
)

pprint(state, sort_dicts=False)
```

### Expected output

```text
Planner Selected: FINISH
```

```python
{
    "user_request": "Demo",
    "current_step": 0,
    "max_steps": 5,
    "actions": [],
    "observations": [],
    "finished": True,
    "final_answer": "No tool result."
}
```

### State transition table

| Stage | Step | Actions | Observations | Finished | Final answer |
|---|---:|---|---|---|---|
| Initial | 0 | `[]` | `[]` | False | `""` |
| FINISH handled | 0 | `[]` | `[]` | True | `"No tool result."` |

### Mental diagram

```text
Create State
     ↓
Call Planner
     ↓
FINISH
     ↓
format_answer()
     ↓
finish()
     ↓
break
     ↓
Return State
```

The executor is never called.

The string `"No tool result."` comes from our simulated formatter. Your actual LLM-based formatter could produce a natural answer using the user request even when no tool was executed.

However, immediate `FINISH` can also represent a premature or incorrect planner decision. Your original loop does not independently verify whether the user's objective has actually been satisfied.

---

## 22. Scenario 5 — Maximum execution steps reached

This scenario exposes one of the most important limitations of your original `loop.py`.

Your state uses:

```python
max_steps = 5
```

Suppose the planner selects a tool five times without returning `FINISH`.

### Notebook Cell 8

```python
state, planner_calls, formatter_calls = (
    await run_scenario(
        ["roll_dice"] * 5 + ["FINISH"]
    )
)

print("Current Step:", state["current_step"])

print("Actions:", state["actions"])

print("Finished:", state["finished"])

print("Final Answer:", repr(state["final_answer"]))

print("Planner Calls:", len(planner_calls))

print("Formatter Calls:", len(formatter_calls))

print("Can Continue:", can_continue(state))
```

### Understanding this expression

```python
["roll_dice"] * 5 + ["FINISH"]
```

creates:

```python
[
    "roll_dice",
    "roll_dice",
    "roll_dice",
    "roll_dice",
    "roll_dice",
    "FINISH"
]
```

The sixth simulated decision is `FINISH`, but the execution engine will never request that decision.

### Expected output

```text
Planner Selected: roll_dice
Planner Selected: roll_dice
Planner Selected: roll_dice
Planner Selected: roll_dice
Planner Selected: roll_dice
Current Step: 5
Actions: ['roll_dice', 'roll_dice', 'roll_dice', 'roll_dice', 'roll_dice']
Finished: False
Final Answer: ''
Planner Calls: 5
Formatter Calls: 0
Can Continue: False
```

### State transition table

| Stage | Step | Recorded actions | Observations | Finished | Final answer |
|---|---:|---:|---:|---|---|
| Initial | 0 | 0 | 0 | False | Empty |
| Execution 1 | 1 | 1 | 1 | False | Empty |
| Execution 2 | 2 | 2 | 2 | False | Empty |
| Execution 3 | 3 | 3 | 3 | False | Empty |
| Execution 4 | 4 | 4 | 4 | False | Empty |
| Execution 5 | 5 | 5 | 5 | False | Empty |
| Next continuation check | 5 | 5 | 5 | False | Empty |

### Why is no final answer generated?

After the fifth tool execution:

```python
state["current_step"] = 5
```

The loop checks:

```python
while can_continue(state):
```

Inside the state function:

```python
5 < 5
```

returns `False`.

Python exits the loop and reaches:

```python
return state
```

The final answer branch has never executed.

### Visualizing the execution budget

```text
Execution budget: five tool operations

[✓ Tool 1] [✓ Tool 2] [✓ Tool 3] [✓ Tool 4] [✓ Tool 5]
                         │
                         ▼
current_step = 5         max_steps = 5
                 5 < 5 → False
                         │
                         ▼
                     Loop exits
                     return state

Planner call 6 and final answer generation never occur.
```

### Fundamental distinction — Stopped vs. finished

| Concept | Meaning |
|---|---|
| Loop stopped | No further execution iterations are permitted |
| Agent finished | `finish()` has explicitly marked completion |
| Task satisfied | The user's actual objective has been achieved |

These three concepts are not necessarily equivalent.

Your current loop can stop without finishing the task.

There is another subtle consequence: if a task genuinely requires exactly five successful tool operations, your original engine still has no remaining iteration in which to ask the planner whether it should return `FINISH`.

We will address execution-budget handling in Phase 9.

---

## 23. Scenario 6 — Planner selects an invalid tool

Suppose the LLM returns:

```python
"unknown_tool"
```

Your original planner does not explicitly validate tool names.

Your original loop also does not perform that validation.

### Notebook Cell 9

```python
try:

    state, planner_calls, formatter_calls = (
        await run_scenario(
            [
                "unknown_tool"
            ]
        )
    )

except ValueError as error:

    print("Execution Error:", error)
```

### Expected output

```text
Planner Selected: unknown_tool
Execution Error: Unknown tool: unknown_tool
```

### Complete execution flow

```text
Planner returns "unknown_tool"
             ↓
Is action == "FINISH"?
             ↓
           False
             ↓
Call executor
             ↓
Executor raises ValueError
             ↓
Original loop is interrupted
             ↓
Exception reaches notebook
```

The exact exception produced by a real MCP client can differ. This scenario deliberately uses a simulated executor that raises `ValueError`.

### State transition table

| Stage | Step | Recorded actions | Observations | Finished | Final answer |
|---|---:|---|---|---|---|
| Initial | 0 | `[]` | `[]` | False | Empty |
| Invalid action selected | 0 | `[]` | `[]` | False | Empty |
| Executor raises exception | 0 | `[]` | `[]` | False | Empty |

This describes the internal state at the point of failure, not a successfully returned state.

The following operations never execute:

```python
add_action(state, action)

record_observation(state, action, observation)

next_step(state)
```

Therefore, the original function does not return its state to the caller in this scenario.

Your original `runner.py` also does not use a `try/finally` block around the call to the execution engine. If an exception propagates, its later `disconnect()` call may be skipped.

This illustrates why error handling and resource cleanup are important in production agents.

---

## 24. Scenario 7 — Planner selects a repeated action

Your original planner includes the following instruction:

```text
Never repeat an action that has already been completed.
```

However, this is a prompt instruction rather than an enforced Python condition.

### Notebook Cell 10

```python
state, planner_calls, formatter_calls = (
    await run_scenario(
        [
            "roll_dice",
            "roll_dice",
            "FINISH"
        ]
    )
)

print("Actions:", state["actions"])

print("Observations:", state["observations"])

print("Current Step:", state["current_step"])

print("Finished:", state["finished"])

print("Final Answer:", state["final_answer"])
```

### Expected output

```text
Planner Selected: roll_dice
Planner Selected: roll_dice
Planner Selected: FINISH
Actions: ['roll_dice', 'roll_dice']
Observations: [{'step': 0, 'action': 'roll_dice', 'observation': '4'}, {'step': 1, 'action': 'roll_dice', 'observation': '4'}]
Current Step: 2
Finished: True
Final Answer: 4 | 4
```

### State transition table

| Stage | Step | Actions | Observations | Finished | Final answer |
|---|---:|---|---|---|---|
| Initial | 0 | None | None | False | Empty |
| First execution | 1 | Dice | `"4"` | False | Empty |
| Repeated execution | 2 | Dice, dice | `"4"`, `"4"` | False | Empty |
| FINISH handled | 2 | Dice, dice | Both results | True | `"4 \| 4"` |

Your original execution engine contains no condition similar to:

```python
if action in state["actions"]:

    raise ValueError("Repeated action.")
```

Consequently, it executes the repeated action.

However, as we discussed in Phase 3, repeating a tool is not always incorrect.

A RAG agent may need to repeat retrieval using a refined search query. A calculation agent may need to call the same calculator several times with different arguments.

A production execution engine should distinguish unnecessary repetition from legitimate repeated tool use.

---

## 25. Scenario 8 — Executor returns an empty observation

Suppose the selected tool executes, but its processed result is an empty string.

### Notebook Cell 11

```python
state, planner_calls, formatter_calls = (
    await run_scenario(
        [
            "roll_dice",
            "FINISH"
        ],
        overrides={
            "roll_dice": ""
        }
    )
)

pprint(state, sort_dicts=False)
```

### Expected output

```text
Planner Selected: roll_dice
Planner Selected: FINISH
```

```python
{
    "user_request": "Demo",
    "current_step": 1,
    "max_steps": 5,
    "actions": ["roll_dice"],
    "observations": [
        {
            "step": 0,
            "action": "roll_dice",
            "observation": ""
        }
    ],
    "finished": True,
    "final_answer": "No tool result."
}
```

### State transition table

| Stage | Step | Actions | Observations | Finished | Final answer |
|---|---:|---|---|---|---|
| Initial | 0 | None | None | False | Empty |
| Empty result recorded | 1 | Dice | `""` | False | Empty |
| FINISH handled | 1 | Dice | `""` | True | `"No tool result."` |

### Why is an empty observation recorded?

Because your original loop does not contain a condition such as:

```python
if not observation:

    ...
```

It directly calls:

```python
record_observation(
    state,
    action,
    observation
)
```

Therefore, even an empty string becomes part of the execution history.

The subsequent planner can receive that observation, but there is no explicit rule in the Python controller requiring it to recover from the empty result.

Our simulated planner returns `FINISH` regardless.

### Agentic AI relationship

A useful observation-processing mechanism should distinguish between successful results, empty results, failed operations, and results requiring further work.

These outcomes may need different execution paths.

---

## 26. Complete comparison of all eight scenarios

| Scenario | Planner calls | Recorded tool executions | Formatter called? | Final `finished` |
|---|---:|---:|---|---|
| Single tool | 2 | 1 | Yes | True |
| Two tools | 3 | 2 | Yes | True |
| Three tools | 4 | 3 | Yes | True |
| Immediate FINISH | 1 | 0 | Yes | True |
| Maximum steps | 5 | 5 | No | False |
| Invalid tool | 1 | 0 | No | No returned state |
| Repeated action | 3 | 2 | Yes | True |
| Empty observation | 2 | 1 | Yes | True |

The scenarios reveal that your execution engine performs coordination, but it does not independently guarantee the correctness of the planner's decisions or the usefulness of every tool result.

That distinction is central to understanding reliable Agentic AI architectures.

---

# Part 5 — Relationship between `loop.py` and LangGraph cyclic execution

## 27. Understanding why LangGraph is useful

You have now understood how your Python execution engine coordinates the entire agent manually.

Consider the original implementation again.

```python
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
```

The debugging print statement and original comments are omitted here to concentrate on the execution logic.

This code contains several independent responsibilities inside one execution controller.

LangGraph provides a way to organize these responsibilities into a graph using three fundamental components:

| LangGraph component | Responsibility |
|---|---|
| State | Maintains shared application information |
| Nodes | Perform individual operations |
| Edges | Determine the next execution destination |

Nodes can execute ordinary Python functions, invoke LLMs, communicate with external tools, or return updates to the shared state. Edges can create sequences, conditional branches, and cycles. [Source: LangGraph Graph API documentation](https://docs.langchain.com/oss/python/langgraph/graph-api).

### The most important conceptual relationship

```text
Your Python agent:

while loop
    ↓
Coordinates repeated function calls
```

```text
LangGraph agent:

Cyclic graph edges
    ↓
Coordinate repeated node execution
```

Both approaches can implement an observation-based agentic feedback cycle.

However, LangGraph provides a dedicated graph execution runtime rather than requiring you to manually write the complete controller inside a `while` loop.

---

## 28. Mapping all seven files to LangGraph responsibilities

| Your original component | Conceptual LangGraph equivalent |
|---|---|
| `state.py` | Graph state schema and state-update logic |
| `planner.py` | Planner or agent node |
| `executor.py` | Custom tool execution node |
| `mcp_client.py` | External tool communication dependency |
| `server.py` | External MCP tool server |
| `loop.py` | Graph structure, conditional routing, and graph runtime |
| `runner.py` | Graph construction, configuration, and invocation |
| `format_answer()` | Final answer node |

These are conceptual relationships rather than exact one-to-one replacements.

For example, `loop.py` is not simply equivalent to a single LangGraph node.

Its responsibilities are distributed across graph edges, routing functions, nodes, and the graph execution runtime.

### Side-by-side architecture

```text
Your Python agent                 LangGraph agent

runner.py                         Graph invocation
    ↓                                   ↓
create_state()                    Initial graph state
    ↓                                   ↓
can_continue()                    Continuation routing
    ↓                                   ↓
planner()                         Planner node
    ↓                                   ↓
Check selected action             Conditional edge
    ↓                                   ↓
execute_action()                  Tool node
    ↓                                   ↓
Update state                      Graph state update
    ↓                                   ↓
next_step()                       Execution counter update
    ↓                                   ↓
Return to the while condition     Return through a cyclic graph edge
```

Both diagrams show the tool execution branch. The completion branch leads toward final answer generation and termination.

---

## 29. Understanding nodes and edges through your existing code

### What is a node?

For our current learning purpose, consider a node a function that performs one particular responsibility within an execution graph.

Your application already contains several functions that could be incorporated into graph nodes.

```python
planner(state, tools)
```

```python
execute_action(action, client)
```

```python
format_answer(state)
```

These functions already provide the fundamental operations.

### What is an edge?

An edge represents a transition from one execution component to another.

For example:

```text
Planner Node → Tool Node
```

means that control moves from the planning component to the tool execution component.

### What is a conditional edge?

A conditional edge chooses a destination according to the current information.

Recall:

```python
if action == "FINISH":
```

In LangGraph, similar logic could determine which node should execute next.

```python
def route_after_planner(state):

    if state["selected_action"] == "FINISH":

        return "answer_node"

    return "tool_node"
```

### What is a cyclic edge?

A cyclic edge allows execution to return to a previously visited node.

```text
Planner Node
      ↓
Tool Node
      ↓
Update State
      ↓
Planner Node again
```

This repeated execution pattern is what makes the graph cyclic.

### Complete conceptual graph

```text
                         START
                           │
                           ▼
          ┌──── Check execution budget ────┐
          │                │               │
          │             Continue      Budget exhausted
          │                │               │
          │                ▼               │
          │           Planner Node         │
          │                │               │
          │                ▼               │
          │    Selected action == FINISH?  │
          │         │             │        │
          │        No            Yes       │
          │         │             │        │
          │         ▼             ▼        │
          │     Tool Node     Answer Node  │
          │         │             │        │
          │         ▼             │        │
          │   Record observation  │        │
          │   Increase step       │        │
          │         │             │        │
          └─────────┘             ▼        │
          Cyclic execution       END ◄─────┘
```

The cyclic edge returns execution to the continuation check after each tool result. The FINISH branch generates the answer, while budget exhaustion provides a separate termination path.

Notice that there is no need for an explicit user-written `while` loop in this graph architecture.

The graph runtime follows the configured edges.

---

## 30. The most important LangGraph concept — Graph state updates

Your original Python application modifies the state directly.

```python
add_action(state, action)

record_observation(
    state,
    action,
    observation
)

next_step(state)
```

A LangGraph node typically returns a dictionary of proposed state updates.

For example:

```python
return {
    "current_step": state["current_step"] + 1,
    "actions": state["actions"] + [action]
}
```

LangGraph applies the returned updates according to the state's configured merge behavior. Without a custom reducer, updated values replace the previous values for those fields. [Source: LangGraph Graph API documentation](https://docs.langchain.com/oss/python/langgraph/graph-api).

### Comparison

| Your current Python state management | Graph-style state management |
|---|---|
| `.append(action)` | Return an updated actions list |
| `current_step += 1` | Return an updated counter |
| Modify dictionary in place | Return state updates |
| Loop manages subsequent calls | Graph runtime manages subsequent nodes |

### Simple Jupyter Notebook example

```python
state = {
    "actions": ["roll_dice"]
}

new_actions = state["actions"] + [
    "current_time"
]

print("Original:", state["actions"])

print("Updated:", new_actions)
```

Expected output:

```text
Original: ['roll_dice']
Updated: ['roll_dice', 'current_time']
```

The `+` operator creates a new list containing the existing elements and the new action.

This is particularly useful when returning state updates from graph nodes.

We will explore reducers, `Annotated`, message-based state, and more advanced state management in Phase 7.

---

# Part 6 — Practical LangGraph implementation of the same workflow

## 31. Building a simplified cyclic graph without an LLM

Now we will build a small LangGraph implementation that reproduces the important workflow of your original `loop.py`.

The purpose is to understand the framework's architecture rather than introduce additional LLM configuration.

We will use the same simulated dice and time results.

You can execute the following cells in your notebook environment where LangGraph is installed.

### Notebook Cell 12 — Import LangGraph components

```python
from typing import TypedDict, NotRequired

from langgraph.graph import (
    StateGraph,
    START,
    END
)

from state import create_state, can_continue
```

### Understanding the imports

| Import | Responsibility |
|---|---|
| `TypedDict` | Describes the expected graph state fields |
| `NotRequired` | Allows a state field to be absent initially |
| `StateGraph` | Builds the graph |
| `START` | Represents the entry point |
| `END` | Represents termination |
| `create_state` | Reuses your existing state initialization |
| `can_continue` | Reuses your existing execution-budget condition |

---

## 32. Notebook Cell 13 — Define the graph state

```python
class AgentState(TypedDict):

    user_request: str

    current_step: int

    max_steps: int

    actions: list[str]

    observations: list[dict]

    finished: bool

    final_answer: str

    selected_action: NotRequired[str]
```

Notice the similarity with your original state dictionary.

We have preserved the original seven state fields and added:

```python
selected_action: NotRequired[str]
```

### Why is this additional field required?

In your original `loop.py`, the selected action is stored in a local variable.

```python
action = planner(state, tools)
```

The same function subsequently passes that variable to the executor.

In our graph implementation, the planner and executor are separate nodes.

Therefore, we need a way to transfer the selected action from one node to another.

We accomplish this through the shared graph state.

```text
Planner Node
      │
      ▼
selected_action = "roll_dice"
      │
      ▼
Shared Graph State
      │
      ▼
Tool Node reads selected_action
```

`NotRequired` indicates that the field does not have to exist in the initial state before the planner makes its first decision.

---

## 33. Notebook Cell 14 — Define the continuation node and routing function

```python
def continuation_node(state):

    return {
        "current_step": state["current_step"]
    }


def route_after_check(state):

    if can_continue(state):

        return "planner_node"

    return END
```

### Relationship with your original code

```python
while can_continue(state):
```

has been separated into a graph continuation node and a routing function.

The continuation node in this example simply returns the unchanged execution counter. The routing function performs the actual continuation check.

If another iteration is permitted, execution proceeds to the planner node.

Otherwise, execution proceeds to `END`.

The explicit continuation node makes the execution cycle easy to visualize.

---

## 34. Notebook Cell 15 — Define the planner node

```python
def planner_node(state):

    required_actions = [
        "roll_dice",
        "current_time"
    ]

    for action in required_actions:

        if action not in state["actions"]:

            return {
                "selected_action": action
            }

    return {
        "selected_action": "FINISH"
    }
```

This is a deterministic planner similar to the one we created during the Phase 3 practice exercises.

It deliberately supports only our fixed two-tool demonstration.

It does not interpret arbitrary natural-language requests.

### Internal execution

When the graph state contains:

```python
"actions": []
```

the node returns:

```python
{
    "selected_action": "roll_dice"
}
```

After the dice result has been recorded:

```python
"actions": ["roll_dice"]
```

the node returns:

```python
{
    "selected_action": "current_time"
}
```

When both actions have been recorded:

```python
{
    "selected_action": "FINISH"
}
```

### Relationship with `planner.py`

Your original planner returns a string.

```python
return "roll_dice"
```

Our graph planner returns a dictionary containing a state update.

```python
return {
    "selected_action": "roll_dice"
}
```

The underlying decision-making responsibility is similar.

The way the decision is communicated to subsequent components is different.

---

## 35. Notebook Cell 16 — Define conditional routing after planning

```python
def route_after_planner(state):

    if state["selected_action"] == "FINISH":

        return "answer_node"

    return "tool_node"
```

This corresponds directly to:

```python
if action == "FINISH":
```

inside your original `loop.py`.

### Internal execution table

| Selected action | Returned destination |
|---|---|
| `roll_dice` | `tool_node` |
| `current_time` | `tool_node` |
| `FINISH` | `answer_node` |

The function does not execute the selected action.

It only returns the name of the component that should execute next.

---

## 36. Notebook Cell 17 — Define the tool execution node

```python
def tool_node(state):

    action = state["selected_action"]

    observation = RESULTS[action]

    return {
        "actions": state["actions"] + [
            action
        ],

        "observations": state["observations"] + [
            {
                "step": state["current_step"],
                "action": action,
                "observation": observation
            }
        ],

        "current_step": state["current_step"] + 1
    }
```

This node combines the following original responsibilities:

```python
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
```

However, instead of directly modifying the state dictionary, it returns updated values.

### Detailed explanation of the important logic

```python
action = state["selected_action"]
```

Retrieves the planning decision stored by the planner node.

```python
observation = RESULTS[action]
```

Retrieves the simulated result corresponding to the selected action.

```python
"actions": state["actions"] + [action]
```

Creates an updated action history.

```python
"observations": state["observations"] + [...]
```

Creates an updated observations list containing the new result.

```python
"current_step": state["current_step"] + 1
```

Returns the updated execution counter.

### Mental diagram

```text
Graph State
     │
     ▼
Read selected_action
     │
     ▼
Execute simulated tool
     │
     ▼
Receive observation
     │
     ▼
Prepare state updates
     │
     ├── Updated actions
     ├── Updated observations
     └── Increased current_step
     │
     ▼
Return updates to graph runtime
```

In a real MCP-based graph, this node could be made asynchronous and reuse your original `execute_action()` function. For this demonstration, a synchronous dictionary lookup is sufficient.

---

## 37. Notebook Cell 18 — Define the final answer node

```python
def answer_node(state):

    answer = " | ".join(
        item["observation"]
        for item in state["observations"]
    )

    return {
        "final_answer": answer,
        "finished": True
    }
```

This node corresponds to the following original completion logic:

```python
answer = format_answer(state)

finish(state, answer)
```

The node generates a simulated answer and returns state updates marking completion.

Notice that there is no `break` statement.

The next configured graph edge will determine when execution terminates.

---

## 38. Notebook Cell 19 — Connect all graph nodes

This is the most important LangGraph code in our current lesson.

```python
builder = StateGraph(AgentState)


builder.add_node(
    "continuation_node",
    continuation_node
)

builder.add_node(
    "planner_node",
    planner_node
)

builder.add_node(
    "tool_node",
    tool_node
)

builder.add_node(
    "answer_node",
    answer_node
)


builder.add_edge(
    START,
    "continuation_node"
)


builder.add_conditional_edges(
    "continuation_node",
    route_after_check
)


builder.add_conditional_edges(
    "planner_node",
    route_after_planner
)


builder.add_edge(
    "tool_node",
    "continuation_node"
)


builder.add_edge(
    "answer_node",
    END
)


graph = builder.compile()
```

## Understanding each important operation

### Part 1 — Create the graph builder

```python
builder = StateGraph(AgentState)
```

Creates a graph builder using our state schema.

### Part 2 — Register the nodes

```python
builder.add_node(
    "planner_node",
    planner_node
)
```

Associates a graph node name with a Python function.

Notice again that:

```python
planner_node
```

is a function reference.

The graph runtime will execute the function at the appropriate point.

The same principle applies to the remaining node registrations.

### Part 3 — Define the entry point

```python
builder.add_edge(
    START,
    "continuation_node"
)
```

Specifies that graph execution starts at the continuation node.

### Part 4 — Define conditional execution

```python
builder.add_conditional_edges(
    "planner_node",
    route_after_planner
)
```

Associates the planner node with our routing function.

The routing function determines whether execution should proceed toward a tool or final answer.

### Part 5 — Create the cycle

```python
builder.add_edge(
    "tool_node",
    "continuation_node"
)
```

**This is the most important line for understanding the relationship between your original `while` loop and LangGraph cyclic execution.**

After a tool node completes, the graph returns to the continuation node.

If the continuation condition is satisfied, the planner node executes again.

```text
Continuation Node
        │
        ▼
Planner Node
        │
        ▼
Tool Node
        │
        └──────────► Continuation Node
```

This connection creates repeated execution without explicitly writing:

```python
while can_continue(state):
```

### Part 6 — Define normal completion

```python
builder.add_edge(
    "answer_node",
    END
)
```

After the answer node completes, execution terminates.

This is conceptually related to your original:

```python
break
```

### Part 7 — Compile the graph

```python
graph = builder.compile()
```

Prepares the configured graph for execution.

We have now specified the nodes, execution relationships, decision branches, and cycle.

LangGraph requires graph compilation before invoking the graph. [Source: LangGraph Graph API documentation](https://docs.langchain.com/oss/python/langgraph/graph-api).

---

## 39. Notebook Cell 20 — Invoke the graph

```python
initial_state = create_state(
    "Roll a dice and tell me the current time."
)

final_state = graph.invoke(
    initial_state
)

pprint(final_state, sort_dicts=False)
```

### Expected output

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
    "final_answer": "4 | 13-12-2026 10:35:00",
    "selected_action": "FINISH"
}
```

The dictionary is formatted for readability.

### Complete graph execution table

| Execution | Node | Current step afterward | Result |
|---:|---|---:|---|
| 1 | Continuation | 0 | Continue |
| 2 | Planner | 0 | Select dice |
| 3 | Tool | 1 | Record dice result |
| 4 | Continuation | 1 | Continue |
| 5 | Planner | 1 | Select time |
| 6 | Tool | 2 | Record time result |
| 7 | Continuation | 2 | Continue |
| 8 | Planner | 2 | Select FINISH |
| 9 | Answer | 2 | Generate answer and finish |
| 10 | END | 2 | Terminate graph |

`END` is a termination marker rather than an ordinary application node.

### Important difference — Tool steps vs. graph execution steps

Your application's:

```python
current_step
```

counts recorded tool executions.

LangGraph's internal execution steps count graph execution progress.

Therefore, two tool executions may involve several graph node executions.

Your custom `max_steps=5` is not equivalent to LangGraph's `recursion_limit=5`.

We deliberately reused your original `can_continue()` logic to preserve your custom tool execution budget.

LangGraph also provides its own runtime limit to guard against excessive graph execution. [Source: LangGraph Graph API documentation](https://docs.langchain.com/oss/python/langgraph/graph-api).

---

## 40. Notebook Cell 21 — Visualize your LangGraph

```python
print(
    graph.get_graph().draw_mermaid()
)
```

This generates a Mermaid representation of the configured graph.

In Jupyter Notebook, you can also try:

```python
from IPython.display import Image, display

display(
    Image(
        graph.get_graph().draw_mermaid_png()
    )
)
```

Depending on the installed packages and rendering method, PNG generation may require access to an external rendering service. The Mermaid text output is a useful alternative if image rendering fails.

### What you should observe

```text
START
  │
  ▼
Continuation Node ◄──────────────────┐
  │                                  │
  ├── Budget exhausted ──► END       │
  │                                  │
  └── Continue                       │
        │                            │
        ▼                            │
      Planner Node                   │
        │                            │
        ├── Tool selected ──► Tool Node
        │                            │
        └── FINISH                   │
              │                      │
              ▼                      │
          Answer Node                │
              │
              ▼
             END
```

The most important relationship to observe is:

```text
Tool Node → Continuation Node → Planner Node
```

This is the graph representation of your original repeated Python execution cycle.

---

# Part 7 — Verification and architecture review

## 41. Programmatic verification using your original `loop.py`

I executed your actual uploaded `run_agent_loop()` function together with your original state management functions, supplying simulated planners, executors, and answer formatters.

All eight execution scenarios behaved as expected.

| Verification scenario | Result |
|---|---|
| Single-tool execution | Passed |
| Two-tool execution | Passed |
| Three-tool execution | Passed |
| Immediate FINISH | Passed |
| Maximum-step exhaustion | Passed |
| Invalid tool exception | Passed |
| Repeated action execution | Passed |
| Empty observation recording | Passed |

The checks also verified the execution counter, observation step numbering, completion flag, final answer, and planner and formatter call counts for the normally terminating scenarios.

A passed test means that the original code behaved as expected, including its known limitations. It does not mean that those limitations have been resolved.

**Verification limitation:** The eight original-loop scenarios were executed programmatically. The LangGraph implementation was checked against the official Graph API documentation, but LangGraph was not installed in my verification environment, so I have not independently executed Notebook Cells 12–21. Their outputs are expected outputs, not measured runtime results.

No live MCP server or LLM was called, and your original seven project files remain unchanged.

---

## 42. Additional Python practice exercises

These exercises will reinforce the workflow and architectural concepts rather than concentrate unnecessarily on basic `while` loop syntax.

| No. | Practice exercise | Learning objective |
|---:|---|---|
| 1 | Pass different planner functions into the same execution engine | Function references |
| 2 | Record a snapshot of state before each planning decision | Mutable objects and execution history |
| 3 | Count the number of planner and executor calls separately | Execution tracking |
| 4 | Simulate immediate completion | Conditional termination |
| 5 | Simulate exhaustion of the maximum execution budget | Execution control |
| 6 | Add action validation before tool execution in a separate practice implementation | Defensive programming |
| 7 | Handle an empty observation using a conditional statement | Result processing |
| 8 | Simulate a tool exception and capture the error | Exception handling |
| 9 | Convert a selected action into a graph state update | LangGraph node design |
| 10 | Implement conditional routing between tool and answer nodes | Graph execution |
| 11 | Create a cyclic graph using a deterministic planner | Observation-based replanning |
| 12 | Compare the final states of the Python loop and LangGraph graph | Architecture verification |

**Study solutions to all 12 Phase 4 practice exercises**

> Teach me the solutions to all 12 Phase 4 loop.py Python practice exercises with beginner-friendly explanations, original project relationships, Jupyter Notebook code, expected outputs, execution tables, and LangGraph cyclic execution relationships. Focus on architecture and execution flow rather than basic while loop syntax.

---

## 43. Phase 4 — Final knowledge assessment

### Test your understanding of loop.py

#### 1. Which file directly imports the six state management functions?

- A. planner.py
- B. loop.py
- C. executor.py
- D. server.py

**Correct answer: loop.py**

loop.py directly imports the functions used to create, update and finalize state.

#### 2. How does loop.py access planner() without directly importing planner.py?

- A. The planner is automatically global
- B. runner.py passes the function as an argument
- C. MCP executes the planner
- D. state.py imports it

**Correct answer: runner.py passes the function as an argument**

The runner supplies the planner function reference to run_agent_loop().

#### 3. Why is state created before the execution loop?

- A. To reset the observations every iteration
- B. To preserve the accumulated execution history
- C. To create a new MCP connection
- D. To execute every tool simultaneously

**Correct answer: To preserve the accumulated execution history**

The same state carries accumulated actions and observations throughout the run.

#### 4. What happens immediately after the executor returns an observation?

- A. The loop always terminates
- B. The action and observation are recorded, then the step increases
- C. The MCP client disconnects
- D. The final answer is always generated

**Correct answer: The action and observation are recorded, then the step increases**

The state-update operations prepare the context for subsequent planning.

#### 5. After two tool executions and a FINISH decision, how many planner calls occurred?

- A. 1
- B. 2
- C. 3
- D. 5

**Correct answer: 3**

There are two tool-selection decisions and one completion decision.

#### 6. Why is break important after finish(state, answer)?

- A. It increases the counter
- B. It stops the remaining tool execution statements in that iteration
- C. It formats the observations
- D. It closes the API client

**Correct answer: It stops the remaining tool execution statements in that iteration**

break prevents FINISH from reaching the tool execution branch.

#### 7. What happens when the original loop reaches max_steps without FINISH?

- A. It automatically generates a final answer
- B. It resets the state
- C. It returns the state without running the completion branch
- D. It executes another tool

**Correct answer: It returns the state without running the completion branch**

The continuation condition becomes false and the loop returns its unfinished state.

#### 8. Does the original loop prevent repeated tool names?

- A. Yes
- B. No

**Correct answer: No**

The original controller contains no repeated-action validation.

#### 9. Does returning FINISH from planner.py immediately update state['finished']?

- A. Yes
- B. No

**Correct answer: No**

The loop calls finish() to perform that state update.

#### 10. Which LangGraph feature conceptually replaces repeated while-loop execution?

- A. Embeddings
- B. Cyclic graph edges
- C. Document chunking
- D. Vector similarity

**Correct answer: Cyclic graph edges**

Cyclic edges allow execution to return to previously visited nodes.

#### 11. Which graph component determines whether execution goes to a tool node or an answer node?

- A. Conditional routing
- B. State initialization
- C. Tool description generation
- D. The MCP connection

**Correct answer: Conditional routing**

Conditional routing evaluates the selected action and returns the next destination.

#### 12. Is current_step in your state necessarily equal to LangGraph's internal execution-step count?

- A. Yes
- B. No

**Correct answer: No**

Your custom counter tracks tool operations; graph execution can involve several nodes per operation.

---

## 44. Phase 4 — Final learning checklist

### Phase 4 learning objectives

- [ ] I understand how runner.py supplies functions and objects to loop.py.
- [ ] I understand direct imports versus runtime dependencies.
- [ ] I understand why state is initialized before the execution loop.
- [ ] I understand the relationship between can_continue() and execution limits.
- [ ] I understand how planner.py receives updated execution history.
- [ ] I understand how executor.py returns observations to loop.py.
- [ ] I understand the sequence of state updates after tool execution.
- [ ] I understand the relationship between FINISH, format_answer(), finish() and break.
- [ ] I understand why planner calls and tool execution counts can differ.
- [ ] I understand all eight execution scenarios.
- [ ] I can test the original loop using simulated dependencies.
- [ ] I understand how graph nodes return state updates.
- [ ] I understand conditional routing in LangGraph.
- [ ] I understand how cyclic graph edges reproduce the repeated agent execution workflow.
- [ ] I understand the current execution engine's limitations.

All Phase 4 learning objectives completed. (When all 15 objectives are checked.)

---

# 45. Final mental model of `loop.py`

Whenever you look at your original execution engine, understand it through the following relationships.

| Code expression | Fundamental responsibility |
|---|---|
| `create_state(user_request)` | Create the agent's working memory |
| `can_continue(state)` | Control the execution budget |
| `planner(state, tools)` | Decide the next action |
| `execute_action(action, client)` | Perform the selected operation |
| `add_action(state, action)` | Remember what was performed |
| `record_observation(...)` | Remember what happened |
| `next_step(state)` | Record execution progress |
| `format_answer(state)` | Generate the user-facing answer |
| `finish(state, answer)` | Mark completion |
| `break` | Stop repeated execution |
| `return state` | Return the accumulated execution information |

### Complete project mental diagram

```text
                     runner.py
                         │
                         ▼
                      loop.py
                         │
                         ▼
                     state.py
                  Initialize state
                         │
                         ▼
                  Can we continue?
                         │
                         ▼
                    planner.py
                  Decide next action
                         │
                ┌────────┴────────┐
                │                 │
             Tool name          FINISH
                │                 │
                ▼                 ▼
           executor.py        runner.py
                │           format_answer()
                ▼                 │
          mcp_client.py           ▼
                │              state.py
                ▼               finish()
            server.py             │
                │                 ▼
                ▼               break
          mcp_client.py           │
                │                 │
                ▼                 │
           executor.py            │
                │                 │
                ▼                 │
           Observation            │
                │                 │
                ▼                 │
             state.py             │
          Record action           │
          Record observation      │
          Increase step           │
                │                 │
                ▼                 │
             loop.py              │
                │                 │
                ▼                 │
          Can we continue?        │
                │                 │
                ├── Yes ──► Planner again
                │                 │
                No                │
                │                 │
                └────────┬────────┘
                         │
                         ▼
                    return state
                         │
                         ▼
                     runner.py
```

---

# 46. Phase 4 — Final learning outcome

The most important lesson from Phase 4 is not the syntax of the `while` loop.

It is understanding how independent software components cooperate to implement an agentic execution lifecycle.

```text
LLM-based decision-making
             +
External tool execution
             +
Shared execution state
             +
Conditional execution control
             +
Repeated planning
             +
Termination mechanism
             =
Stateful Agentic AI Application
```

Your current project teaches you how to implement this architecture manually using Python.

LangGraph provides a framework for organizing and executing similar architectures using shared state, nodes, edges, conditional routing, and cyclic execution.

**Your `loop.py` is essentially a manually implemented agent orchestration engine. Understanding its workflow provides an important foundation for understanding what LangGraph automates for you.**

---

# Next Phase — Phase 5: Detailed Explanation of `runner.py`

In Phase 5, we will understand how the entire application is initialized, configured, and executed.

We will particularly concentrate on the following expressions.

### Importing independent application components

```python
from planner import planner

from executor import execute_action

from loop import run_agent_loop
```

### Establishing the MCP connection

```python
client = await connect()

tools = await discover_tools(client)
```

### Passing dependencies into the execution engine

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

### Generating the final answer using an LLM

```python
def format_answer(state):
```

### Python application entry point

```python
if __name__ == "__main__":

    asyncio.run(main())
```

Our maximum attention will be given to application orchestration, first-class functions, higher-order functions, dependency injection, variable scope, the two different client objects, final answer generation, and the relationship between application entry points and LangGraph graph invocation.

### Overall learning progress

4 of 9 phases covered

- [x] Phase 1 — Complete project architecture
- [x] Phase 2 — executor.py
- [x] Phase 3 — planner.py
- [x] Phase 4 — loop.py
- [ ] **Phase 5 — runner.py (Application Orchestration)**

**Start Phase 5 — runner.py**

> Start teaching me Phase 5 — Detailed Explanation of runner.py according to our approved Updated Teaching Plan — Stateful MCP-Based Agentic AI Loop. Give maximum attention to application orchestration, file relationships, function references, higher-order functions, dependency injection, variable scope, LLM final answer generation, Jupyter Notebook examples, and LangGraph graph invocation. Avoid unnecessary repetition of concepts already covered.
