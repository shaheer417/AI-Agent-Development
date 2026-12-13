# Phase 3 — Detailed Explanation of `planner.py`

## Stateful MCP-Based Agentic AI Loop

In Phase 1, we understood the complete project architecture and the relationships between all seven Python files.

In Phase 2, we studied `executor.py` and understood how a selected action is executed through MCP and how a structured tool result is converted into an observation.

Now, we will study one of the most important components of our Agentic AI application: **the decision-making mechanism of the AI agent.**

The executor answers the question:

> How should the selected action be executed?

The planner answers a completely different question:

> What action should the agent perform next, considering the user's request and everything that has happened so far?

This phase is particularly important because the concepts behind your `planner.py` are directly related to agent nodes, dynamic tool selection, conditional routing, and observation-based decision-making in LangGraph.

We will follow the approved teaching methodology and give maximum attention to Python programming logic, internal execution processes, practical Jupyter Notebook examples, and Agentic AI concepts.

---

## 1. Current learning progress

### Stateful Agentic AI learning roadmap

Phase 3 of 9

| Phase | Status |
|---|---|
| Phase 1 — Complete project architecture | Covered |
| Phase 2 — executor.py | Covered |
| Phase 3 — planner.py | Current lesson — LLM decision-making (Current phase) |
| Phase 4 — loop.py | Core agent execution engine |
| Phase 5 — runner.py | Application orchestration |
| Phase 6 — End-to-end execution | Complete application flow |
| Phase 7 — Relationship with LangGraph | Graph-based agents |
| Phase 8 — Python practice exercises | Practical implementations |
| Phase 9 — Limitations and improvements | Production readiness |

## 2. Learning objectives of Phase 3

| Topic | Explanation priority |
|---|---|
| Purpose of the planner | Very high |
| `build_tool_descriptions()` | Maximum |
| Python functions and parameters | Detailed |
| `for` loops | Very detailed |
| String concatenation | Very detailed |
| Multiline f-strings | Very detailed |
| Dynamic prompt generation | Maximum |
| State-based decision-making | Maximum |
| LLM communication | Detailed |
| Response extraction | Very detailed |
| Observation-based replanning | Maximum |
| LangGraph relationships | Very detailed |
| Jupyter Notebook practical examples | Very detailed |

---

# Part 1 — Understanding the original `planner.py`

## 3. Complete original source code

The following is your original uploaded `planner.py` implementation.

```python
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)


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


def planner(state, tools):

    tool_descriptions = build_tool_descriptions(tools)

    prompt = f"""
You are an AI Planner.

Your job is to decide ONLY the next action.

User Request:
{state["user_request"]}

Completed Actions:
{state["actions"]}

Previous Observations:
{state["observations"]}

Available Tools:
{tool_descriptions}

Rules:

1. Choose only ONE next action.
2. Never repeat an action that has already been completed.
3. Use the observations to decide what is still required.
4. If the user's request has been completely satisfied, return FINISH.
5. Return ONLY the tool name or FINISH.
6. Do not explain your answer.

Next Action:
"""

    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=[
            {
                "role": "system",
                "content": "You are an AI planner."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content.strip()
```

Source reference: uploaded `planner.py`, lines 1–78 (original citation: turn2file3).

We can divide this entire file into five logical sections.

| Section | Responsibility |
|---|---|
| Imports and configuration | Prepare the LLM client |
| `build_tool_descriptions()` | Convert discovered tools into readable text |
| `planner(state, tools)` | Receive the current execution context |
| Dynamic prompt generation | Prepare instructions and execution information for the LLM |
| LLM communication and response extraction | Obtain the next selected action |

Understanding these five sections individually will make the entire file much easier to understand.

---

## 4. Understanding the fundamental responsibility of the planner

The planner is the **decision-making component of your AI agent**.

Recall that the executor does not decide which tool should be executed.

It simply receives an action such as:

```python
"roll_dice"
```

and executes that action.

But who decides that `"roll_dice"` is the appropriate action?

That is the responsibility of `planner.py`.

### Input and output of the planner

```text
state                                      tools
User request, completed actions           Available MCP tools and
and previous observations                  their descriptions
             │                                  │
             └──────────────┬───────────────────┘
                            ▼
                    planner(state, tools)
                    Build the dynamic prompt
                            │
                            ▼
                    Large Language Model
                    Evaluate the supplied information and select the next action
                            │
                            ▼
                    Selected action
                    "roll_dice" or another tool name or "FINISH"
```

### Example user request

```text
Generate a password and tell me the current time.
```

The planner receives three available tools:

```text
current_time

roll_dice

generate_password
```

A possible sequence of planner decisions is:

| Planner call | Selected action | Reason |
|---:|---|---|
| 1 | `generate_password` | Password generation is required |
| 2 | `current_time` | The time is still required |
| 3 | `FINISH` | Both requested operations have been completed |

The planner does not necessarily generate this complete sequence in its first call.

Instead, your current implementation asks the LLM to select **only one next action at a time**.

This is an important distinction.

### Complete planning vs. incremental planning

```text
Complete planning:

User Request
     ↓
Create an entire plan
     ↓
[Action 1, Action 2, Action 3]
     ↓
Execute the planned sequence
```

```text
Incremental planning — Your current implementation:

User Request
     ↓
Decide Action 1
     ↓
Execute Action 1
     ↓
Receive Observation 1
     ↓
Decide Action 2 using updated information
     ↓
Execute Action 2
     ↓
Receive Observation 2
     ↓
Decide whether to FINISH
```

Your implementation follows the second approach.

It is a simplified form of **incremental, observation-based planning**.

The actual action order depends on the LLM's response. The planner may also make incorrect decisions, which is why programmatic validation is important.

---

## 5. Lines 1–10 — Imports and LLM configuration

We will cover this section practically without spending unnecessary time on concepts you already understand.

```python
from openai import OpenAI
from dotenv import load_dotenv
import os
```

### Line 1

```python
from openai import OpenAI
```

Imports the `OpenAI` client class from the OpenAI Python SDK.

Your planner uses this client to send instructions to an LLM and receive a response.

### Line 2

```python
from dotenv import load_dotenv
```

Imports the function that loads environment variables from a `.env` file.

### Line 3

```python
import os
```

Imports Python's built-in `os` module.

In your implementation, it is used to retrieve configuration values from environment variables.

### Line 5

```python
load_dotenv()
```

Loads environment configuration so that the application can access values such as:

```dotenv
BASE_URL=your_provider_base_url
API_KEY=your_api_key
MODEL=your_model_name
```

These are placeholders, not actual credentials.

### Lines 7–10

```python
client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)
```

This creates an LLM client object.

| Expression | Responsibility |
|---|---|
| `OpenAI(...)` | Creates the API client |
| `os.getenv("BASE_URL")` | Retrieves the configured API endpoint |
| `os.getenv("API_KEY")` | Retrieves the API credential |
| `client =` | Stores the initialized client object |

Your code uses the OpenAI SDK, but because you provide a configurable `base_url`, the intended provider may be OpenAI or another compatible API provider.

The actual provider and model depend on your environment configuration.

### Important distinction — Two different clients in your project

The variable name `client` appears in several files, but it does not always refer to the same type of object.

| LLM client | MCP client |
|---|---|
| Created using `OpenAI(...)` | Created using `Client("server.py")` |
| Used for decision-making | Used for external tool communication |
| Sends prompts to an LLM | Sends tool execution requests |
| Used by `planner.py` | Used by `executor.py` and `mcp_client.py` |
| Returns an LLM response | Returns an MCP tool result |

### Simple mental diagram

```text
                    AI Agent
                        │
           ┌────────────┴────────────┐
           │                         │
           ▼                         ▼
       LLM Client                MCP Client
           │                         │
           ▼                         ▼
       LLM API                   MCP Server
           │                         │
           ▼                         ▼
     Selected Action              Tool Result
```

This distinction is extremely important.

The LLM client decides which tool should be selected by generating a response to your prompt.

The MCP client communicates with the server to execute the selected tool.

---

# Part 2 — Detailed Python explanation of `build_tool_descriptions()`

## 6. Why do we need `build_tool_descriptions()`?

This is the first major function inside your planner.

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

Before explaining each line, we need to understand the problem this function solves.

Recall the following code inside `runner.py`.

```python
tools = await discover_tools(client)
```

The MCP client retrieves the available tools from the server.

These tools are returned as objects containing information such as tool names, descriptions, and input schemas.

However, your planner uses a text-based prompt.

Therefore, you need a mechanism to convert the discovered tool objects into readable textual descriptions.

That is exactly what `build_tool_descriptions()` does.

**Input — Discovered tool objects**

| Tool | Description |
|---|---|
| current_time | Return the current date and time. |
| roll_dice | Roll a six-sided dice. |
| generate_password | Generate a secure password. |

```text
                  ↓
      build_tool_descriptions(tools)
      Loop through tool objects and format their attributes
                  ↓
Output — One multiline Python string
```

```text
Tool:
current_time

Description:
Return the current date and time.

----------------------------

Tool:
roll_dice

Description:
Roll a six-sided dice.

----------------------------

Tool:
generate_password

Description:
Generate a secure password.

----------------------------
```

**The purpose of this function is to make the available tool capabilities understandable to the LLM through the prompt.**

It does not execute any tools, communicate with the LLM, or decide which tool should be selected.

It only prepares information.

---

## 7. Line 13 — Understanding the function definition

```python
def build_tool_descriptions(tools):
```

Let's divide this expression into three parts.

### Part 1 — `def`

```python
def
```

The Python keyword used to define a function.

### Part 2 — Function name

```python
build_tool_descriptions
```

The name describes the responsibility of the function.

It builds descriptions of available tools.

### Part 3 — Function parameter

```python
(tools)
```

The function accepts one parameter named `tools`.

This parameter receives the collection of discovered MCP tool objects.

### Where does the `tools` parameter come from?

The information travels through four functions.

```text
runner.py

tools = await discover_tools(client)
                 │
                 ▼
run_agent_loop(..., tools, client)
                 │
                 ▼
loop.py

action = planner(state, tools)
                 │
                 ▼
planner.py

tool_descriptions = build_tool_descriptions(tools)
```

Notice that the same collection of discovered tools is passed between multiple functions.

The planner does not need to reconnect to the MCP server every time it makes a decision.

It receives the previously discovered tools from the execution loop.

### Parameter and argument distinction

Inside your planner:

```python
tool_descriptions = build_tool_descriptions(tools)
```

The `tools` inside the function call is the **argument**.

Inside the function definition:

```python
def build_tool_descriptions(tools):
```

The `tools` is the **parameter**.

Python associates the supplied argument with that parameter when the function is called.

---

## 8. Understanding the structure of `tools`

This is where the object and attribute concepts from Phase 2 become useful again.

In `executor.py`, we studied:

```python
result.content
```

Now, in `planner.py`, we are studying:

```python
tool.name
```

and:

```python
tool.description
```

All three expressions use Python object attribute access.

### Jupyter Notebook — Practice Cell 1

Create a simulated tool class.

```python
class Tool:

    def __init__(self, name, description):

        self.name = name

        self.description = description
```

This is a simple teaching class that imitates the two attributes used by your original planner.

It is not the complete MCP tool class.

### Line-by-line explanation

```python
class Tool:
```

Defines a blueprint for creating tool objects.

```python
def __init__(self, name, description):
```

Defines the initialization method.

It receives the name and description of a tool.

```python
self.name = name
```

Stores the supplied name inside the object's `name` attribute.

```python
self.description = description
```

Stores the supplied description inside the object's `description` attribute.

### Jupyter Notebook — Practice Cell 2

Create three tool objects.

```python
tools = [
    Tool(
        "current_time",
        "Return the current date and time."
    ),
    Tool(
        "roll_dice",
        "Roll a six-sided dice."
    ),
    Tool(
        "generate_password",
        "Generate a secure password."
    )
]
```

This creates a list containing three objects.

### Internal structure

```text
tools
│
├── Index 0
│   └── Tool object
│       ├── name = "current_time"
│       └── description = "Return the current date and time."
│
├── Index 1
│   └── Tool object
│       ├── name = "roll_dice"
│       └── description = "Roll a six-sided dice."
│
└── Index 2
    └── Tool object
        ├── name = "generate_password"
        └── description = "Generate a secure password."
```

Now execute:

```python
print(tools[0].name)

print(tools[0].description)

print(tools[1].name)

print(tools[2].description)
```

### Expected output

```text
current_time
Return the current date and time.
roll_dice
Generate a secure password.
```

Notice the similarity with Phase 2.

| Executor | Planner |
|---|---|
| `result.content[0].text` | `tools[0].name` |
| Access content object | Access tool object |
| Retrieve its text | Retrieve its name |
| Process external results | Process available tool information |

You are applying the same Python fundamentals to a different Agentic AI responsibility.

---

## 9. Line 15 — Understanding `descriptions = ""`

```python
descriptions = ""
```

This creates an empty Python string.

We can verify its data type.

```python
descriptions = ""

print(type(descriptions))

print(len(descriptions))
```

### Expected output

```text
<class 'str'>
0
```

The string has zero characters.

### Why do we initialize an empty string?

Because we want to gradually build a larger string by adding information about each available tool.

This introduces the concept of an **accumulator variable**.

An accumulator is a variable that gradually collects or combines information during repeated execution.

### Simple numerical accumulator

```python
total = 0

for number in [10, 20, 30]:

    total += number

print(total)
```

Expected output:

```text
60
```

### Internal execution table

| Iteration | Number | Previous total | Updated total |
|---:|---:|---:|---:|
| Initial | — | — | 0 |
| 1 | 10 | 0 | 10 |
| 2 | 20 | 10 | 30 |
| 3 | 30 | 30 | 60 |

The variable `total` gradually accumulates numbers.

Your planner follows the same basic principle, but it accumulates strings instead.

### String accumulator example

#### Jupyter Notebook — Practice Cell 3

```python
descriptions = ""

names = [
    "current_time",
    "roll_dice",
    "generate_password"
]

for name in names:

    descriptions += name + "\n"

print(descriptions)
```

### Expected output

```text
current_time
roll_dice
generate_password
```

### Internal execution

Initially:

```python
descriptions = ""
```

After the first iteration:

```python
descriptions = "current_time\n"
```

After the second iteration:

```python
descriptions = "current_time\nroll_dice\n"
```

After the third iteration:

```python
descriptions = (
    "current_time\nroll_dice\ngenerate_password\n"
)
```

The variable gradually collects the information.

### Connecting with your previous learning

In `state.py`, we used:

```python
state["actions"].append(action)
```

to accumulate actions inside a list.

In `planner.py`, we use:

```python
descriptions += ...
```

to accumulate formatted text inside a string.

| State management | Tool description generation |
|---|---|
| Starts with `[]` | Starts with `""` |
| Accumulates list elements | Accumulates text |
| Uses `.append()` | Uses `+=` |
| List is mutable | String is immutable |

Python strings are immutable. Each string concatenation produces a string value, and the assignment updates the variable to refer to that value.

The original string is not modified in place in the same way as a list.

---

## 10. Line 17 — Understanding `for tool in tools:`

```python
for tool in tools:
```

This is one of the most important Python expressions inside your planner.

It tells Python to iterate over the collection of available tools, one element at a time.

### Understanding the difference between `tool` and `tools`

```python
for tool in tools:
```

| Variable | Responsibility |
|---|---|
| `tools` | The complete collection of tool objects |
| `tool` | The individual tool object being processed in the current iteration |

The difference between the singular and plural names is intentional.

`tools` represents the collection.

`tool` represents one object selected from that collection.

### Jupyter Notebook — Practice Cell 4

Using the tool objects created in Practice Cell 2:

```python
for tool in tools:

    print(tool.name)

    print(tool.description)

    print("----------------------------")
```

### Expected output

```text
current_time
Return the current date and time.
----------------------------
roll_dice
Roll a six-sided dice.
----------------------------
generate_password
Generate a secure password.
----------------------------
```

### First iteration

Python assigns the first object to the variable `tool`.

Conceptually:

```python
tool = tools[0]
```

Therefore:

```python
tool.name
```

returns:

```python
"current_time"
```

And:

```python
tool.description
```

returns:

```python
"Return the current date and time."
```

### Second iteration

Conceptually:

```python
tool = tools[1]
```

Now:

```python
tool.name
```

returns:

```python
"roll_dice"
```

### Third iteration

Conceptually:

```python
tool = tools[2]
```

Now:

```python
tool.name
```

returns:

```python
"generate_password"
```

### Interactive `for` loop explorer

**Explore for tool in tools**

| Index | Tool | Current iteration |
|---|---|---|
| [0] | current_time | 1 of 3 |
| [1] | roll_dice | 2 of 3 |
| [2] | generate_password | 3 of 3 |

```text
tool = tools[0]

tool.name
"current_time"

tool.description
"Return the current date and time."
```

```text
tool = tools[1]

tool.name
"roll_dice"

tool.description
"Roll a six-sided dice."
```

```text
tool = tools[2]

tool.name
"generate_password"

tool.description
"Generate a secure password."
```

### Complete execution table

| Iteration | Current `tool` | `tool.name` |
|---:|---|---|
| 1 | First object | `current_time` |
| 2 | Second object | `roll_dice` |
| 3 | Third object | `generate_password` |
| After iteration 3 | No more elements | Loop terminates |

### Important Agentic AI concept — Dynamic tool discovery

Notice that your code does not explicitly write:

```python
print(tools[0].name)

print(tools[1].name)

print(tools[2].name)
```

Instead, it uses:

```python
for tool in tools:
```

This means that the function can process a varying number of tools.

If the MCP server provides three tools, the loop performs three iterations.

If the server provides ten tools, it performs ten iterations.

You do not need to rewrite this loop whenever the number of discovered tools changes.

However, because your application discovers tools when the runner starts, changes to the server's tool collection are not automatically reflected during an existing agent run unless you rediscover them.

---

## 11. Line 19 — Understanding `descriptions += f"""`

This is one of the most important Python expressions in the entire `build_tool_descriptions()` function.

```python
descriptions += f"""
Tool:
{tool.name}

Description:
{tool.description}

----------------------------
"""
```

This expression combines four important Python concepts.

| Python concept | Expression | Responsibility |
|---|---|---|
| String accumulation | `descriptions` | Stores the collected tool information |
| Augmented assignment | `+=` | Adds new text to existing text |
| f-string | `f` | Inserts dynamic Python values |
| Multiline string | `"""` | Allows text to span multiple lines |

We will understand each concept separately before combining them.

### Part A — Understanding string concatenation

String concatenation means combining two or more strings.

#### Simple example

```python
first_name = "Ahmed"

last_name = "Ali"

full_name = first_name + " " + last_name

print(full_name)
```

Expected output:

```text
Ahmed Ali
```

Python combines the three strings into one new string.

```text
"Ahmed" + " " + "Ali"
         ↓
    "Ahmed Ali"
```

### Part B — Understanding `+=`

Consider the following example.

```python
message = "Hello"

message += " Python"

print(message)
```

Expected output:

```text
Hello Python
```

The expression:

```python
message += " Python"
```

has the same practical effect here as:

```python
message = message + " Python"
```

Let's understand the internal execution.

Initially:

```python
message = "Hello"
```

Then:

```python
message = "Hello" + " Python"
```

Finally:

```python
message = "Hello Python"
```

The previous value is preserved and the new text is added to it.

### Why not simply use `=`?

Consider this incorrect alternative for our tool description builder.

```python
descriptions = ""

for name in [
    "current_time",
    "roll_dice",
    "generate_password"
]:

    descriptions = name

print(descriptions)
```

Expected output:

```text
generate_password
```

Why did we lose the other two tool names?

Because the assignment operator replaces the previous value during every iteration.

### Internal execution comparison

| Iteration | Using `=` | Using `+=` with a newline |
|---:|---|---|
| Initial | `""` | `""` |
| 1 | `current_time` | `current_time` |
| 2 | `roll_dice` | `current_time`, `roll_dice` |
| 3 | `generate_password` | All three tool names |

### Interactive string accumulation explorer

**Compare string assignment and accumulation**

| Mode | Python operation | Explanation |
|---|---|---|
| Using += | `descriptions += name + "\n"` | Previous information is preserved as new text is added. |
| Using = | `descriptions = name` | Previous information is replaced during each iteration. |

| Completed iterations | Current value of descriptions — Using += | Current value of descriptions — Using = |
|---:|---|---|
| Initial (0 / 3) | `""` | `""` |
| 1 / 3 | `"current_time\n"` | `current_time` |
| 2 / 3 | `"current_time\nroll_dice\n"` | `roll_dice` |
| 3 / 3 | `"current_time\nroll_dice\ngenerate_password\n"` | `generate_password` |

This is why your original planner uses:

```python
descriptions += ...
```

If you replaced it with:

```python
descriptions = ...
```

the LLM would receive information about only the last discovered tool, assuming the collection contains at least one tool.

This small Python mistake could significantly affect the agent's ability to select tools.

---

## 12. Understanding f-strings

The letter `f` before the quotation marks creates a formatted string literal, commonly known as an **f-string**.

### Basic example

```python
name = "Ahmed"

message = f"My name is {name}."

print(message)
```

Expected output:

```text
My name is Ahmed.
```

The curly braces tell Python to evaluate the expression inside them and insert its formatted value into the string.

### What happens without `f`?

```python
name = "Ahmed"

message = "My name is {name}."

print(message)
```

Expected output:

```text
My name is {name}.
```

Without the `f` prefix, Python treats the curly braces and their contents as ordinary characters.

### Comparison

| Expression | Result |
|---|---|
| `"Hello {name}"` | `Hello {name}` |
| `f"Hello {name}"` | `Hello Ahmed` |

### Using object attributes inside f-strings

Recall our simulated tool class.

```python
tool = Tool(
    "roll_dice",
    "Roll a six-sided dice."
)
```

Now we can write:

```python
message = f"Available tool: {tool.name}"

print(message)
```

Expected output:

```text
Available tool: roll_dice
```

Python evaluates:

```python
tool.name
```

which returns:

```python
"roll_dice"
```

Then Python inserts the value into the formatted string.

### Using dictionary values inside f-strings

This will become particularly important when we study the planner's dynamic prompt.

```python
state = {
    "user_request": "Roll a dice.",
    "current_step": 0
}

message = f"User Request: {state['user_request']}"

print(message)
```

Expected output:

```text
User Request: Roll a dice.
```

### Using Python expressions inside f-strings

```python
actions = [
    "roll_dice",
    "current_time"
]

message = f"Total completed actions: {len(actions)}"

print(message)
```

Expected output:

```text
Total completed actions: 2
```

The expression inside the curly braces does not have to be a simple variable.

It can also contain function calls, dictionary access, object attribute access, calculations, and other valid Python expressions.

### Fundamental connection with Agentic AI

F-strings allow your application to convert dynamic Python data into text that an LLM can consume.

```text
Python variables
       +
Object attributes
       +
State dictionaries
       +
Execution history
       ↓
Formatted string
       ↓
LLM prompt
```

This is why string formatting is such an important Python skill for building AI applications.

---

## 13. Understanding triple quotation marks `"""`

Your planner needs to construct text that spans multiple lines.

Instead of writing:

```python
description = "Tool:\nroll_dice\n\nDescription:\nRoll a six-sided dice."
```

Python allows you to write:

```python
description = """Tool:
roll_dice

Description:
Roll a six-sided dice."""
```

Both strings contain the same text.

### Expected output

```text
Tool:
roll_dice

Description:
Roll a six-sided dice.
```

Triple quotation marks are useful when constructing prompts because they allow you to preserve line breaks and organize instructions into sections.

### Combining multiline strings and f-strings

#### Jupyter Notebook — Practice Cell 5

```python
tool = Tool(
    "roll_dice",
    "Roll a six-sided dice."
)

description = f"""
Tool:
{tool.name}

Description:
{tool.description}

----------------------------
"""

print(description)
```

Expected output:

```text

Tool:
roll_dice

Description:
Roll a six-sided dice.

----------------------------

```

Python performs two operations.

First, it evaluates the expressions:

```python
tool.name

tool.description
```

Then, it inserts their values into the multiline string.

### Important detail — Leading and trailing newlines

Notice that your original string begins on the line immediately after:

```python
f"""
```

It also ends after the separator on a new line.

Therefore, each generated tool description includes a leading newline and a trailing newline.

You can inspect the exact string representation using `repr()`.

```python
print(repr(description))
```

Expected output:

```text
'\nTool:\nroll_dice\n\nDescription:\nRoll a six-sided dice.\n\n----------------------------\n'
```

We studied `repr()` during Phase 2.

Here, it helps us inspect whitespace and line breaks that are otherwise difficult to see.

---

## 14. Lines 19–27 — Combining the complete description-generation logic

We are now ready to understand the complete expression.

```python
descriptions += f"""
Tool:
{tool.name}

Description:
{tool.description}

----------------------------
"""
```

Imagine that Python is executing the first iteration of:

```python
for tool in tools:
```

The current object is:

```python
tool = tools[0]
```

Its attributes contain:

```python
tool.name = "current_time"

tool.description = "Return the current date and time."
```

Python constructs the following text:

```text
Tool:
current_time

Description:
Return the current date and time.

----------------------------
```

Then Python concatenates it with the existing value of `descriptions`.

### First iteration

Initially:

```python
descriptions = ""
```

After the first iteration:

```text
Tool:
current_time

Description:
Return the current date and time.

----------------------------
```

### Second iteration

The current object becomes:

```python
tool = tools[1]
```

Python generates another block and appends it to the existing string.

The accumulated value now contains:

```text
Tool:
current_time

Description:
Return the current date and time.

----------------------------

Tool:
roll_dice

Description:
Roll a six-sided dice.

----------------------------
```

### Third iteration

The current object becomes:

```python
tool = tools[2]
```

The final accumulated string contains all three descriptions.

```text
Tool:
current_time

Description:
Return the current date and time.

----------------------------

Tool:
roll_dice

Description:
Roll a six-sided dice.

----------------------------

Tool:
generate_password

Description:
Generate a secure password.

----------------------------
```

### Interactive description-generation simulator

**build_tool_descriptions() execution simulator**

#### Completed iterations: 0 / 3

No tool objects have been processed yet.

Current value of descriptions:

```text
""
```

Data type: str

0 tool descriptions accumulated

#### Completed iterations: 1 / 3

Most recently processed object: **current_time**

Return the current date and time.

Current value of descriptions:

```text

Tool:
current_time

Description:
Return the current date and time.

----------------------------
```

Data type: str

1 tool descriptions accumulated

#### Completed iterations: 2 / 3

Most recently processed object: **roll_dice**

Roll a six-sided dice.

Current value of descriptions:

```text

Tool:
current_time

Description:
Return the current date and time.

----------------------------

Tool:
roll_dice

Description:
Roll a six-sided dice.

----------------------------
```

Data type: str

2 tool descriptions accumulated

#### Completed iterations: 3 / 3

Most recently processed object: **generate_password**

Generate a secure password.

Current value of descriptions:

```text

Tool:
current_time

Description:
Return the current date and time.

----------------------------

Tool:
roll_dice

Description:
Roll a six-sided dice.

----------------------------

Tool:
generate_password

Description:
Generate a secure password.

----------------------------
```

Data type: str

3 tool descriptions accumulated

### Complete mental diagram

```text
descriptions = ""
        │
        ▼
First tool object
        │
        ▼
Generate formatted string
        │
        ▼
Append using +=
        │
        ▼
Second tool object
        │
        ▼
Generate formatted string
        │
        ▼
Append using +=
        │
        ▼
Third tool object
        │
        ▼
Generate formatted string
        │
        ▼
Append using +=
        │
        ▼
One complete description string
```

The function is essentially transforming a collection of Python objects into a single human-readable string.

---

## 15. Line 29 — Understanding `return descriptions`

```python
return descriptions
```

After the `for` loop completes, Python returns the accumulated string to the function's caller.

Recall that the function is called from inside `planner()`.

```python
tool_descriptions = build_tool_descriptions(tools)
```

Therefore, the returned value is assigned to the variable:

```python
tool_descriptions
```

### Understanding the complete function relationship

```text
Inside build_tool_descriptions():

descriptions = ""
        ↓
Process all tool objects
        ↓
Accumulate formatted strings
        ↓
return descriptions
        ↓
Inside planner():

tool_descriptions = returned string
```

### Important Python concept — Local variables

These two variable names are different.

```python
descriptions
```

belongs to the local scope of `build_tool_descriptions()`.

```python
tool_descriptions
```

belongs to the local scope of `planner()`.

The `return` statement transfers the resulting value from one function to the other.

### Why is the indentation of `return` important?

Consider this incorrect implementation.

```python
def build_tool_descriptions(tools):

    descriptions = ""

    for tool in tools:

        descriptions += f"""
Tool:
{tool.name}

Description:
{tool.description}
"""

        return descriptions
```

Here, the `return` statement is inside the `for` loop.

What happens?

Python processes the first tool and immediately terminates the function.

The remaining tools are never processed.

### Comparison

| Return statement location | Behavior |
|---|---|
| Inside the `for` loop | Returns after processing the first tool |
| Outside the `for` loop | Returns after processing all tools |

Your original implementation correctly places the `return` statement outside the `for` loop but inside the function.

### Jupyter Notebook — Practice Cell 6

Execute your original function with the simulated tools created earlier.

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


tool_descriptions = build_tool_descriptions(tools)

print(tool_descriptions)

print(type(tool_descriptions))
```

Expected output:

```text

Tool:
current_time

Description:
Return the current date and time.

----------------------------

Tool:
roll_dice

Description:
Roll a six-sided dice.

----------------------------

Tool:
generate_password

Description:
Generate a secure password.

----------------------------

<class 'str'>
```

We have now understood every important Python expression inside `build_tool_descriptions()`.

---

## 16. Additional Python scenarios based on `build_tool_descriptions()`

These examples will strengthen your understanding of loops, objects, conditions, list comprehension, and string generation.

They are independent teaching examples. We are not modifying your original planner implementation.

### Scenario 1 — Extract only tool names

```python
tool_names = []

for tool in tools:

    tool_names.append(tool.name)

print(tool_names)
```

Expected output:

```python
['current_time', 'roll_dice', 'generate_password']
```

The empty list stores each tool's name.

During every iteration:

```python
tool_names.append(tool.name)
```

accesses the current object's name attribute and adds it to the list.

#### Alternative using list comprehension

```python
tool_names = [
    tool.name
    for tool in tools
]

print(tool_names)
```

The output is identical.

This expression will become useful when validating whether the LLM has selected an actual available tool.

### Scenario 2 — Extract only tool descriptions

```python
descriptions = [
    tool.description
    for tool in tools
]

print(descriptions)
```

Expected output:

```python
[
    'Return the current date and time.',
    'Roll a six-sided dice.',
    'Generate a secure password.'
]
```

The displayed list is expanded for readability.

Notice that this time we are extracting:

```python
tool.description
```

instead of:

```python
tool.name
```

### Scenario 3 — Convert tool objects into dictionaries

```python
tool_information = [
    {
        "name": tool.name,
        "description": tool.description
    }
    for tool in tools
]

from pprint import pprint

pprint(tool_information, sort_dicts=False)
```

Expected output:

```python
[
    {
        'name': 'current_time',
        'description': 'Return the current date and time.'
    },
    {
        'name': 'roll_dice',
        'description': 'Roll a six-sided dice.'
    },
    {
        'name': 'generate_password',
        'description': 'Generate a secure password.'
    }
]
```

This example transforms object attributes into dictionary values.

Compare the three structures.

| Approach | Returned data structure |
|---|---|
| `build_tool_descriptions(tools)` | One multiline string |
| `[tool.name for tool in tools]` | List of strings |
| Dictionary-based list comprehension | List of dictionaries |

The same source information can be organized differently depending on the application's requirements.

### Scenario 4 — Generate numbered tool descriptions

```python
descriptions = ""

for index, tool in enumerate(tools, start=1):

    descriptions += (
        f"{index}. {tool.name}: "
        f"{tool.description}\n"
    )

print(descriptions)
```

Expected output:

```text
1. current_time: Return the current date and time.
2. roll_dice: Roll a six-sided dice.
3. generate_password: Generate a secure password.
```

The new concept is:

```python
enumerate(tools, start=1)
```

It provides both a counter and the current tool object.

| Iteration | `index` | `tool.name` |
|---:|---:|---|
| 1 | 1 | `current_time` |
| 2 | 2 | `roll_dice` |
| 3 | 3 | `generate_password` |

Here, the counter is used to make the tool descriptions easier to read.

### Scenario 5 — Filter tools that have not been executed

```python
completed_actions = [
    "roll_dice"
]

remaining_tools = [
    tool
    for tool in tools
    if tool.name not in completed_actions
]

for tool in remaining_tools:

    print(tool.name)
```

Expected output:

```text
current_time
generate_password
```

### Line-by-line understanding of the list comprehension

```python
remaining_tools = [
    tool
    for tool in tools
    if tool.name not in completed_actions
]
```

The expression has three important parts.

| Part | Responsibility |
|---|---|
| `tool` | Determines what is added to the new list |
| `for tool in tools` | Iterates over all available tools |
| `if tool.name not in completed_actions` | Filters out previously completed actions |

### Internal execution table

| Current tool | Already completed? | Include in new list? |
|---|---|---|
| `current_time` | No | Yes |
| `roll_dice` | Yes | No |
| `generate_password` | No | Yes |

### Traditional `for` loop equivalent

```python
remaining_tools = []

for tool in tools:

    if tool.name not in completed_actions:

        remaining_tools.append(tool)
```

Both approaches produce the same collection of remaining tool objects.

### Agentic AI relationship

Your original planner instructs the LLM not to repeat completed actions.

This alternative Python example demonstrates how an application could enforce a similar restriction programmatically by filtering available tools.

However, some tasks legitimately require repeated use of a tool, especially when the arguments differ. A production agent should not universally prohibit tool repetition.

### Scenario 6 — Build tool descriptions using `join()`

```python
description_blocks = []

for tool in tools:

    block = f"""
Tool:
{tool.name}

Description:
{tool.description}

----------------------------
"""

    description_blocks.append(block)


descriptions = "".join(description_blocks)

print(descriptions)
```

Here, instead of repeatedly concatenating a string, we collect individual description blocks inside a list and join them into one string.

### Alternative using list comprehension

```python
descriptions = "".join(
    [
        f"""
Tool:
{tool.name}

Description:
{tool.description}

----------------------------
"""
        for tool in tools
    ]
)

print(descriptions)
```

These approaches produce the same text as the original function for our simulated tools.

For large collections of strings, collecting blocks and using `join()` is a useful pattern.

However, your original `for` loop and `+=` implementation is perfectly suitable for understanding the fundamental logic.

### Scenario 7 — No tools are available

```python
empty_tools = []

descriptions = build_tool_descriptions(empty_tools)

print(repr(descriptions))
```

Expected output:

```text
''
```

Why?

Because:

```python
for tool in empty_tools:
```

has no elements to iterate over.

Python skips the loop body entirely and reaches:

```python
return descriptions
```

The function returns its initial empty string.

This is an important edge case.

Your original planner does not explicitly handle the absence of tools. It would still construct a prompt and call the LLM with an empty available-tools section.

---

# Part 3 — Understanding the main `planner()` function and dynamic prompts

## 17. Line 31 — Understanding `def planner(state, tools):`

```python
def planner(state, tools):
```

This is the main decision-making function of your AI agent.

It receives two inputs.

| Parameter | Information provided |
|---|---|
| `state` | What the user wants and what the agent has already done |
| `tools` | What operations the agent is capable of performing |

These two inputs provide different types of context.

### Input 1 — Agent state

Suppose the user asks:

```text
Roll a dice and tell me the current time.
```

The initial state is:

```python
state = {
    "user_request": "Roll a dice and tell me the current time.",
    "current_step": 0,
    "max_steps": 5,
    "actions": [],
    "observations": [],
    "finished": False,
    "final_answer": ""
}
```

### Input 2 — Available tools

Conceptually:

```python
tools = [
    Tool("current_time", "Return the current date and time."),
    Tool("roll_dice", "Roll a six-sided dice."),
    Tool("generate_password", "Generate a secure password.")
]
```

The state describes the current situation.

The tools describe the available capabilities.

### Mental model

```text
STATE
"What needs to be done?"
"What has already happened?"

                 +

TOOLS
"What operations are available?"

                 ↓

            planner()

                 ↓

"What should happen next?"
```

### Why does the planner receive `state` instead of only `user_request`?

This is a very important architectural question.

Imagine that your planner accepted only:

```python
def planner(user_request, tools):
```

It would receive the user's original request and available tools.

However, on subsequent calls, it would not receive information about previously executed actions.

For example:

| Planner call | User request | Previous results provided? |
|---|---|---|
| First | Roll a dice and tell me the current time. | No |
| Second | Roll a dice and tell me the current time. | No |
| Third | Roll a dice and tell me the current time. | No |

The model might repeatedly select the same tool because it has not been informed about what has already happened.

Your actual implementation solves this problem by accepting the entire state dictionary.

```python
def planner(state, tools):
```

The planner can then extract the relevant execution history.

**The state is what makes subsequent planning decisions context-aware.**

---

## 18. Line 33 — Understanding `tool_descriptions = build_tool_descriptions(tools)`

```python
tool_descriptions = build_tool_descriptions(tools)
```

Now you should be able to understand this expression much more easily.

Python first executes:

```python
build_tool_descriptions(tools)
```

The function receives the collection of tool objects, processes them through a `for` loop, and returns one complete string.

Python then assigns the returned string to:

```python
tool_descriptions
```

### Internal execution process

```text
tools
  │
  ├── Tool object 1
  ├── Tool object 2
  └── Tool object 3
          │
          ▼
build_tool_descriptions(tools)
          │
          ▼
One multiline string
          │
          ▼
tool_descriptions
```

### Verify the returned information

```python
tool_descriptions = build_tool_descriptions(tools)

print(type(tool_descriptions))

print(tool_descriptions)
```

Expected data type:

```text
<class 'str'>
```

### Important distinction between the two variables

| Variable | Data type | Contains |
|---|---|---|
| `tools` | Collection of tool objects | Tool names, descriptions and potentially other metadata |
| `tool_descriptions` | String | Formatted textual descriptions |

The original tool collection still exists.

We have not converted the original objects into strings permanently.

Instead, we have created a new string representation containing selected information from those objects.

This distinction matters because the application still needs the actual tool information, whereas the LLM needs understandable context.

---

## 19. Lines 35–62 — Understanding the complete dynamic prompt

This is the heart of the planner's decision-making logic.

```python
prompt = f"""
You are an AI Planner.

Your job is to decide ONLY the next action.

User Request:
{state["user_request"]}

Completed Actions:
{state["actions"]}

Previous Observations:
{state["observations"]}

Available Tools:
{tool_descriptions}

Rules:

1. Choose only ONE next action.
2. Never repeat an action that has already been completed.
3. Use the observations to decide what is still required.
4. If the user's request has been completely satisfied, return FINISH.
5. Return ONLY the tool name or FINISH.
6. Do not explain your answer.

Next Action:
"""
```

Source reference: uploaded `planner.py`, lines 35–62 (original citation: turn2file3).

Before studying individual expressions, understand that this prompt contains two categories of information.

### Category 1 — Static information

Static information remains the same during each planner call.

```text
You are an AI Planner.

Your job is to decide ONLY the next action.
```

The six rules are also static instructions.

### Category 2 — Dynamic information

Dynamic information is generated from Python variables and can change between calls.

```python
{state["user_request"]}

{state["actions"]}

{state["observations"]}

{tool_descriptions}
```

### Prompt structure

```text
Role and objective
Static instructions
You are an AI Planner. Decide only the next action.

User request
Dynamic information from state
state["user_request"]

Completed actions
Dynamic execution history
state["actions"]

Previous observations
Dynamic tool results
state["observations"]

Available tools
Generated from discovered tool objects
tool_descriptions

Decision rules and output instructions
Static instructions
Select one tool name or FINISH.
                │
                ▼
Complete dynamic prompt
Sent to the LLM
```

This approach is an example of **dynamic prompt construction**.

Instead of writing a fixed prompt that never changes, your Python application constructs a new prompt containing the latest information each time the planner is called.

---

## 20. Understanding the role and objective instructions

```text
You are an AI Planner.

Your job is to decide ONLY the next action.
```

These instructions establish the intended responsibility of the LLM.

A general-purpose LLM can perform many different tasks, such as answering questions, writing code, generating summaries, and explaining concepts.

However, inside your `planner.py`, you do not want the LLM to perform all those responsibilities.

You want it to make a specific decision.

### Without a focused planning instruction

The user asks:

```text
Roll a dice and tell me the current time.
```

An LLM might respond with a natural-language answer:

```text
Certainly! I can help you roll a dice and check the current time.
```

But this response is not useful to your executor.

The executor expects an actual tool name.

### With a focused planning instruction

The expected response is:

```text
roll_dice
```

This string can be passed directly to the executor.

### Comparing the two outputs

| General assistant | Agent planner |
|---|---|
| Generates conversational responses | Generates action decisions |
| Can explain its answer | Expected to return only the action |
| Responds directly to the user | Responds to the agent execution engine |
| Output is intended for a human | Output is intended for Python code |

This is an example of **task specialization through prompting**.

The prompt instructs the LLM to perform a specific responsibility within a larger application.

However, the instruction does not guarantee that the model will always comply.

---

## 21. Understanding `{state["user_request"]}`

Consider this portion of your original prompt.

```python
User Request:
{state["user_request"]}
```

The complete prompt is an f-string.

Therefore, Python evaluates:

```python
state["user_request"]
```

and inserts its value into the prompt.

### Jupyter Notebook — Practice Cell 7

You can execute this example with your existing `state.py` file.

```python
from state import create_state

state = create_state(
    "Roll a dice and tell me the current time."
)

prompt = f"""
User Request:
{state["user_request"]}
"""

print(prompt)
```

### Expected output

```text

User Request:
Roll a dice and tell me the current time.

```

### Internal execution

```python
state["user_request"]
```

returns:

```python
"Roll a dice and tell me the current time."
```

Python inserts that string into the prompt.

### Why is the original user request included in every planner call?

Because the agent needs to know its original objective throughout the entire execution process.

Suppose one tool has already been executed.

The planner still needs to determine whether other parts of the original request remain incomplete.

The original request acts as the reference point against which the model evaluates its progress.

```text
Original User Request
          │
          ▼
Compare with completed actions
          │
          ▼
Compare with previous observations
          │
          ▼
Decide what is still required
```

Without the original request, the model would receive execution history without sufficient information about the goal.

---

## 22. Understanding `{state["actions"]}`

The next part of your prompt is:

```python
Completed Actions:
{state["actions"]}
```

Recall that the `actions` key contains a list.

Initially:

```python
state["actions"] = []
```

### First planner call

```python
prompt = f"""
Completed Actions:
{state["actions"]}
"""

print(prompt)
```

Expected output:

```text

Completed Actions:
[]

```

The LLM receives a textual representation of an empty list.

### After executing the first tool

Suppose the agent executes:

```python
"roll_dice"
```

The agent loop calls:

```python
add_action(state, "roll_dice")
```

The state now contains:

```python
state["actions"] = [
    "roll_dice"
]
```

### Jupyter Notebook — Practice Cell 8

```python
from state import add_action

add_action(state, "roll_dice")

prompt = f"""
Completed Actions:
{state["actions"]}
"""

print(prompt)
```

### Expected output

```text

Completed Actions:
['roll_dice']

```

Python converts the list into a textual representation while formatting the f-string.

### Important Python concept — Automatic formatting of lists

Consider:

```python
actions = [
    "roll_dice",
    "current_time"
]

message = f"Completed Actions: {actions}"

print(message)

print(type(message))
```

Expected output:

```text
Completed Actions: ['roll_dice', 'current_time']
<class 'str'>
```

Notice that `actions` is still a list.

However, `message` is a string containing a textual representation of that list.

### Why is this information important for the planner?

The planner can use the action history to identify operations that have already been performed.

| State | Meaning conveyed to the planner |
|---|---|
| `[]` | No actions have been recorded |
| `['roll_dice']` | Dice-rolling action has been recorded |
| `['roll_dice', 'current_time']` | Both actions have been recorded |

The LLM uses this information together with the user's request and observations.

It does not directly inspect the original Python list; it receives the formatted text through the API request.

---

## 23. Understanding `{state["observations"]}`

This is one of the most important expressions for understanding observation-based planning.

```python
Previous Observations:
{state["observations"]}
```

The observations contain the information returned by previously executed tools.

Recall our earlier learning:

```python
record_observation(
    state,
    action,
    observation
)
```

This function records an observation dictionary inside the state's observations list.

### Difference between actions and observations

| Actions | Observations |
|---|---|
| Describe what was performed | Describe what happened after performing it |
| Store tool names | Store tool results and related information |
| Example: `"roll_dice"` | Example: `"4"` |

Knowing that a tool was executed is not always enough.

The agent also needs to know its result.

### Jupyter Notebook — Practice Cell 9

Continue from the previous practice cells.

```python
from state import record_observation, next_step

record_observation(
    state,
    "roll_dice",
    "4"
)

next_step(state)

prompt = f"""
Previous Observations:
{state["observations"]}
"""

print(prompt)
```

### Expected output

```text

Previous Observations:
[{'step': 0, 'action': 'roll_dice', 'observation': '4'}]

```

### Internal execution process

The state contains:

```python
"observations": [
    {
        "step": 0,
        "action": "roll_dice",
        "observation": "4"
    }
]
```

Python evaluates:

```python
state["observations"]
```

This retrieves the entire list.

Python then formats that list as text inside the prompt.

### Object relationship diagram

```text
state
│
└── observations
    │
    └── Index 0
        │
        ├── step: 0
        ├── action: "roll_dice"
        └── observation: "4"
                  │
                  ▼
          Dynamic f-string
                  │
                  ▼
[{'step': 0, 'action': 'roll_dice', 'observation': '4'}]
                  │
                  ▼
                LLM
```

### Important Agentic AI concept — Feedback from the environment

Imagine a RAG agent that searches a knowledge base.

The first tool might return:

```text
No relevant documents found.
```

The next decision could be to rewrite the search query.

However, if the first tool returns:

```text
Five highly relevant documents found.
```

The next decision might instead be to generate an answer.

The same tool was executed in both situations, but its results were different.

| Previous action | Previous observation | Possible next action |
|---|---|---|
| Retrieve documents | No relevant documents found | Rewrite query |
| Retrieve documents | Highly relevant documents found | Generate answer |
| Query database | No matching records | Refine query |
| Query database | Matching records found | Process records |

These are conceptual examples of more advanced agents, not additional tools currently present in your project.

**Observations allow an agent to choose subsequent actions based on what actually happened, rather than simply following a predetermined sequence.**

---

## 24. Understanding `{tool_descriptions}`

The next part of the prompt is:

```python
Available Tools:
{tool_descriptions}
```

This expression inserts the complete string returned by:

```python
build_tool_descriptions(tools)
```

### Example

```python
tool_descriptions = build_tool_descriptions(tools)

prompt = f"""
Available Tools:
{tool_descriptions}
"""

print(prompt)
```

Expected output:

```text

Available Tools:

Tool:
current_time

Description:
Return the current date and time.

----------------------------

Tool:
roll_dice

Description:
Roll a six-sided dice.

----------------------------

Tool:
generate_password

Description:
Generate a secure password.

----------------------------

```

### How does the LLM know which tool is relevant?

The model receives the tool names and their descriptions.

It can use the semantic meaning of those descriptions to select a relevant tool.

For example:

| User request | Relevant tool description | Expected selection |
|---|---|---|
| Tell me what time it is. | Return the current date and time. | `current_time` |
| Give me a random dice result. | Roll a six-sided dice. | `roll_dice` |
| Create a strong password. | Generate a secure password. | `generate_password` |

Notice that the user's natural-language request does not necessarily contain the exact tool name.

For example:

```text
What time is it?
```

does not contain:

```python
"current_time"
```

The model can use its understanding of language to associate the request with the appropriate tool description.

### Important clarification

Your planner does not implement semantic search using embeddings or a vector database.

It simply provides all discovered tool descriptions to the LLM and asks the LLM to select the appropriate action.

### Why are descriptive tool names important?

Compare the following two examples.

| Poorly described tool | Clearly described tool |
|---|---|
| Name: `tool_1` | Name: `current_time` |
| Description: Performs a task. | Description: Return the current date and time. |

The second example provides much more meaningful context for decision-making.

Tool descriptions are therefore an important part of designing reliable Agentic AI applications.

---

## 25. Understanding all six planner rules

Your planner prompt contains six instructions.

We will now study why each rule exists and how it connects with the agent execution loop.

### Rule 1 — Choose only ONE next action.

Your execution loop expects a single action.

```python
action = planner(state, tools)
```

It then passes that action to:

```python
observation = await execute_action(
    action,
    client
)
```

Your current executor accepts one tool name.

Therefore, a response such as:

```text
roll_dice
```

fits the execution architecture.

A response such as:

```text
roll_dice, current_time
```

does not represent a single valid tool name.

The executor could attempt to call a nonexistent tool with that entire string as its name.

This rule aligns the expected LLM output with the Python function's input requirements.

### Rule 2 — Never repeat an action that has already been completed.

The planner receives:

```python
state["actions"]
```

Suppose:

```python
state["actions"] = ["roll_dice"]
```

The model is instructed to avoid selecting that action again.

This helps prevent unnecessary repetition in your current learning project.

However, the original implementation does not contain a Python condition enforcing this restriction.

For example, it does not contain:

```python
if action in state["actions"]:

    raise ValueError("Action already completed.")
```

The original code relies on the LLM following the prompt instruction.

### Rule 3 — Use the observations to decide what is still required.

The planner receives:

```python
state["observations"]
```

This information allows it to evaluate the results of previous tool executions.

The intended behavior is to make decisions using evidence from earlier steps.

This is the observation-based replanning mechanism we discussed previously.

### Rule 4 — If the user's request has been completely satisfied, return FINISH.

`FINISH` is a special control signal in your application.

It is not an MCP tool name.

Recall your `loop.py`:

```python
if action == "FINISH":

    answer = format_answer(state)

    finish(state, answer)

    break
```

When the planner returns `FINISH`, Python follows the completion path instead of executing another tool.

```text
Planner returns action
          │
          ▼
Is action == "FINISH"?
     │             │
    Yes            No
     │             │
     ▼             ▼
Generate final   Execute selected
answer           MCP tool
     │             │
     ▼             ▼
Finish agent     Update state
```

This is conceptually related to conditional routing in LangGraph.

### Rule 5 — Return ONLY the tool name or FINISH.

This rule defines the expected output format.

For your current three tools, the expected outputs are:

```python
"current_time"

"roll_dice"

"generate_password"

"FINISH"
```

The model should not return:

```text
I think the next action should be roll_dice.
```

That natural-language response does not match any available tool name.

### Rule 6 — Do not explain your answer.

Your planner is an internal application component.

Its purpose is not to explain decisions to the user.

It is expected to communicate a machine-usable decision to the agent loop.

The final natural-language answer is generated separately by:

```python
format_answer(state)
```

inside `runner.py`.

### Complete rule-to-architecture mapping

| Rule | Architectural responsibility |
|---|---|
| Choose one action | Sequential tool execution |
| Never repeat completed actions | Action history awareness |
| Use observations | Feedback-based decision-making |
| Return `FINISH` when complete | Task termination signal |
| Return only tool name or `FINISH` | Output format |
| Do not explain | Separate planning from answer generation |

### Very important distinction — Prompt instructions vs. Python enforcement

| Prompt instruction | Python enforcement |
|---|---|
| Asks the model to behave in a certain way | Explicitly controls permitted behavior in code |
| Model may not follow it | Condition determines execution path |
| Uses natural language | Uses programmatic validation |
| Influences model decisions | Can reject invalid model outputs |

For example:

```python
# Natural-language instruction:
# Never repeat an action.
```

is different from:

```python
if action in state["actions"]:

    raise ValueError("Repeated action.")
```

The first influences the LLM.

The second explicitly enforces a restriction.

Your current planner mainly relies on prompt instructions. We will explore more reliable validation mechanisms later in this lesson.

---

# Part 4 — LLM communication and response extraction

## 26. Lines 64–76 — Sending the prompt to the LLM

After generating the complete prompt, your planner executes the following code.

```python
response = client.chat.completions.create(
    model=os.getenv("MODEL"),
    messages=[
        {
            "role": "system",
            "content": "You are an AI planner."
        },
        {
            "role": "user",
            "content": prompt
        }
    ]
)
```

Until this point, everything inside your planner has been ordinary Python logic.

We have used:

- Functions.
- Variables.
- Lists and dictionaries.
- Object attributes.
- `for` loops.
- String concatenation.
- Multiline f-strings.

This is the point where your application actually communicates with the LLM.

### Part A — Understanding `client.chat.completions.create()`

```python
client.chat.completions.create()
```

Let's break down this expression.

| Expression | Responsibility |
|---|---|
| `client` | The initialized API client object |
| `.chat` | Accesses chat-related API functionality |
| `.completions` | Accesses Chat Completions functionality |
| `.create()` | Sends a request to generate a model response |

This expression uses a chain of object attributes followed by a method call.

Recall the expression we studied in Phase 2:

```python
result.content[0].text
```

Both expressions require Python to navigate through an object structure.

However, the final part of the planner expression is a callable method:

```python
.create()
```

whereas `.text` in your executor accesses a stored attribute.

### Part B — Understanding `model=os.getenv("MODEL")`

```python
model=os.getenv("MODEL")
```

The `os.getenv()` function retrieves the configured model name from your environment variables.

Conceptually, suppose your environment contains:

```dotenv
MODEL=example-model
```

Python retrieves:

```python
"example-model"
```

and supplies that value to the API method.

The effective function call becomes conceptually equivalent to:

```python
client.chat.completions.create(
    model="example-model",
    messages=[...]
)
```

The model name determines which configured model will process the request.

The example name above is only a placeholder, not an actual model identifier.

### Part C — Understanding `messages=[...]`

This is another important Python data structure.

```python
messages=[
    {
        "role": "system",
        "content": "You are an AI planner."
    },
    {
        "role": "user",
        "content": prompt
    }
]
```

The `messages` argument contains a list of dictionaries.

You have already studied this data structure extensively in `state.py`.

For example:

```python
state["observations"] = [
    {
        "step": 0,
        "action": "roll_dice",
        "observation": "4"
    }
]
```

Your planner uses a similar nested data structure to communicate with the LLM.

### Mental diagram

```text
messages
│
├── Index 0
│   └── Dictionary
│       ├── role: "system"
│       └── content: "You are an AI planner."
│
└── Index 1
    └── Dictionary
        ├── role: "user"
        └── content: Complete dynamic prompt
```

### Jupyter Notebook — Practice Cell 10

```python
prompt = """
User Request:
Roll a dice.

Next Action:
"""

messages = [
    {
        "role": "system",
        "content": "You are an AI planner."
    },
    {
        "role": "user",
        "content": prompt
    }
]

print(messages[0]["role"])

print(messages[0]["content"])

print(messages[1]["role"])

print(messages[1]["content"])
```

### Expected output

```text
system
You are an AI planner.
user

User Request:
Roll a dice.

Next Action:

```

### Understanding the message roles

| Role | Purpose in your implementation |
|---|---|
| `system` | Establishes the intended behavior of the model |
| `user` | Supplies the dynamic planning prompt |
| `assistant` | Identifies a response generated by the model |

Your original request contains two messages: one system message and one user message.

The current Chat Completions API also supports developer messages, and the recommended instruction role can vary by model. We are preserving and studying your existing implementation rather than changing its API format. [Original source reference: turn997993view2]

### Important clarification — Does the user message contain only the user's original question?

No.

Inside your implementation:

```python
{
    "role": "user",
    "content": prompt
}
```

the `prompt` variable contains the complete generated text.

That includes the original user request, completed actions, previous observations, available tools, and all six planner rules.

Therefore, the actual model input is much richer than the original question typed by the user.

---

## 27. Understanding `response =`

```python
response = client.chat.completions.create(...)
```

The API method sends the request to the configured LLM provider.

When the operation completes successfully, it returns a response object.

Python stores that object in the variable:

```python
response
```

This is similar to the assignment we studied in `executor.py`.

### Previous executor example

```python
result = await execute_tool(client, action)
```

### Current planner example

```python
response = client.chat.completions.create(...)
```

| Executor | Planner |
|---|---|
| Communicates with an MCP server | Communicates with an LLM API |
| Receives a structured tool result | Receives a structured model response |
| Stores it in `result` | Stores it in `response` |
| Extracts tool text | Extracts the selected action |

In both cases, the variable stores the complete returned object, rather than only the specific text that we ultimately need.

### Is the planner asynchronous?

Your original planner is defined using:

```python
def planner(state, tools):
```

not:

```python
async def planner(state, tools):
```

It also uses the synchronous `OpenAI` client.

Therefore, this API call is synchronous.

Even though your `run_agent_loop()` is asynchronous, the synchronous planner call blocks its execution while waiting for the LLM response. It can also block other tasks running on the same event-loop thread.

Compare:

| Operation | Original implementation |
|---|---|
| Planner communication | Synchronous |
| MCP tool communication | Asynchronous |
| Agent execution loop | Asynchronous function |
| Tool execution order | Sequential |

This is an important architectural distinction, but we will not go into advanced asynchronous programming theory at this stage.

---

## 28. Line 78 — Understanding `return response.choices[0].message.content.strip()`

```python
return response.choices[0].message.content.strip()
```

This is another extremely important Python expression in your planner.

It combines the following concepts.

| Python concept | Expression |
|---|---|
| Object access | `response` |
| Attribute access | `.choices` |
| List indexing | `[0]` |
| Nested attribute access | `.message` |
| Retrieving generated text | `.content` |
| String method | `.strip()` |
| Returning a value | `return` |

In Phase 2, we studied:

```python
result.content[0].text
```

Now we will apply the same approach to a more deeply nested response.

### Understanding the LLM response structure

The Chat Completions API returns an object containing a collection of generated choices. Each choice includes a message, and the message's content can contain the generated text. [Original source references: turn331458view0, turn331458view1]

Conceptually, a successful response from your planner might look like this:

```python
ChatCompletion(
    choices=[
        Choice(
            message=ChatCompletionMessage(
                role="assistant",
                content="\nroll_dice\n"
            )
        )
    ]
)
```

This is a simplified representation for learning purposes. The actual SDK response contains additional attributes and metadata.

### Internal object structure

```text
response — ChatCompletion object
│
└── choices — List of generated choices
    │
    └── Index [0] — First choice object
        │
        └── message — Chat completion message object
            ├── role: "assistant"
            └── content: "\nroll_dice\n"
                         │
                         ▼
                   Apply .strip()
                         │
                         ▼
                    "roll_dice"
                    Final action string
```

---

## 29. Breaking down the response extraction expression

Do not attempt to memorize this complete expression as a single operation.

```python
response.choices[0].message.content.strip()
```

Instead, understand it as a sequence of operations.

### Step 1 — `response`

```python
response
```

Refers to the complete object returned by the LLM API.

### Step 2 — `response.choices`

```python
response.choices
```

Accesses the collection of generated choices.

Conceptually:

```python
[
    Choice(
        message=ChatCompletionMessage(
            content="\nroll_dice\n"
        )
    )
]
```

### Step 3 — `response.choices[0]`

```python
response.choices[0]
```

Selects the first choice object.

Remember that Python list indexing starts at zero.

### Step 4 — `response.choices[0].message`

```python
response.choices[0].message
```

Accesses the generated message contained in the first choice.

### Step 5 — `response.choices[0].message.content`

```python
response.choices[0].message.content
```

Retrieves the generated text.

For our example, the value is:

```python
"\nroll_dice\n"
```

### Step 6 — `.strip()`

```python
response.choices[0].message.content.strip()
```

Removes leading and trailing whitespace characters from the generated string.

The returned value becomes:

```python
"roll_dice"
```

### Complete internal execution table

| Expression | Retrieved information | Data type |
|---|---|---|
| `response` | Complete API response | Response object |
| `response.choices` | Collection of choices | List |
| `response.choices[0]` | First choice | Choice object |
| `response.choices[0].message` | Generated message | Message object |
| `response.choices[0].message.content` | Generated text | String in this example |
| `response.choices[0].message.content.strip()` | Cleaned action | String |

### Alternative expanded implementation

The original expression can be divided into smaller operations.

```python
choices = response.choices

first_choice = choices[0]

message = first_choice.message

content = message.content

action = content.strip()

return action
```

For a valid response containing text, this performs the same extraction as:

```python
return response.choices[0].message.content.strip()
```

The expanded approach can be particularly useful when debugging an unfamiliar response object.

---

## 30. Understanding the Python `.strip()` method

The `.strip()` method removes leading and trailing whitespace from a string.

This includes spaces, tabs, and newline characters.

### Scenario 1 — Removing spaces

```python
action = "   roll_dice   "

cleaned_action = action.strip()

print(repr(cleaned_action))
```

Expected output:

```text
'roll_dice'
```

### Scenario 2 — Removing newline characters

```python
action = "\ncurrent_time\n"

cleaned_action = action.strip()

print(repr(cleaned_action))
```

Expected output:

```text
'current_time'
```

### Scenario 3 — Removing tabs and spaces

```python
action = "\t  FINISH  \n"

cleaned_action = action.strip()

print(repr(cleaned_action))
```

Expected output:

```text
'FINISH'
```

### Why is `.strip()` important in your agent?

Recall the condition in `loop.py`.

```python
if action == "FINISH":
```

Suppose the LLM returns:

```python
action = "\nFINISH\n"
```

Without using `.strip()`:

```python
print(action == "FINISH")
```

Expected output:

```text
False
```

Why?

Because the two strings are not identical.

One contains newline characters, while the other does not.

Now:

```python
action = action.strip()

print(action == "FINISH")
```

Expected output:

```text
True
```

### Mental diagram

```text
Original model output

"\nFINISH\n"
      │
      ▼
   .strip()
      │
      ▼
"FINISH"
      │
      ▼
action == "FINISH"
      │
      ▼
     True
      │
      ▼
Generate final answer
```

Therefore, this small Python string method directly affects the agent's ability to recognize its termination signal.

### Interactive `.strip()` explorer

**Experiment with action normalization**

Simulated LLM output: `"  FINISH  "`

| Example | Before .strip() | Length | After .strip() | Length | `action == "FINISH"` | Matches a permitted action? |
|---|---|---:|---|---:|---|---|
| Tool with newlines | `"\nroll_dice\n"` | 11 | `"roll_dice"` | 9 | False | Yes |
| FINISH with spaces | `"  FINISH  "` | 10 | `"FINISH"` | 6 | True | Yes |
| Invalid response | `"The next action is roll_dice."` | 29 | `"The next action is roll_dice."` | 29 | False | No |

This simulator illustrates whitespace removal for the example action strings. The allowed-action check is an additional demonstration, not a validation check implemented by your original planner.

### Important limitation of `.strip()`

The `.strip()` method does not understand the meaning of a string.

It does not automatically extract a valid tool name from a sentence.

| Raw model output | After `.strip()` | Valid expected action? |
|---|---|---|
| `"  roll_dice  "` | `"roll_dice"` | Yes |
| `"\nFINISH\n"` | `"FINISH"` | Yes |
| `"finish"` | `"finish"` | No |
| `"roll_dice."` | `"roll_dice."` | No |
| `"The next action is roll_dice."` | Same sentence | No |
| `"roll_dice, current_time"` | Same string | No |
| `"   "` | `""` | No |

This demonstrates the difference between **output normalization** and **output validation**.

Normalization cleans or standardizes a value.

Validation checks whether that value satisfies the application's requirements.

Your original code normalizes whitespace, but it does not explicitly validate the selected action.

---

## 31. Jupyter Notebook — Simulating the complete LLM response object

We will now recreate the response hierarchy using simple Python classes.

This exercise does not require the OpenAI SDK, an API key, or a live LLM.

### Practice Cell 11 — Create the simulated response classes

```python
class Message:

    def __init__(self, content):

        self.content = content


class Choice:

    def __init__(self, message):

        self.message = message


class Response:

    def __init__(self, choices):

        self.choices = choices
```

### Understanding the three classes

| Class | Contains |
|---|---|
| `Message` | Generated text |
| `Choice` | A message object |
| `Response` | A list of choice objects |

Notice that these classes are connected through object attributes.

### Practice Cell 12 — Create the complete response

```python
response = Response(
    [
        Choice(
            Message(
                "\nroll_dice\n"
            )
        )
    ]
)
```

### Internal execution

Python first creates:

```python
Message("\nroll_dice\n")
```

This produces an object containing the generated text.

Then:

```python
Choice(message)
```

conceptually stores that message inside a choice object.

Finally:

```python
Response([choice])
```

conceptually stores the choice inside a list belonging to the response object.

### Practice Cell 13 — Extract the generated action

```python
print(type(response).__name__)

print(type(response.choices).__name__)

print(type(response.choices[0]).__name__)

print(type(response.choices[0].message).__name__)

print(repr(response.choices[0].message.content))

print(response.choices[0].message.content.strip())
```

### Expected output

```text
Response
list
Choice
Message
'\nroll_dice\n'
roll_dice
```

### Connecting with your original planner

Your actual planner performs:

```python
return response.choices[0].message.content.strip()
```

Our simulated response allows you to understand every operation in that expression without needing to make a live API request.

### Additional practice — Multiple choices

```python
response = Response(
    [
        Choice(Message("roll_dice")),
        Choice(Message("current_time")),
        Choice(Message("generate_password"))
    ]
)

print(response.choices[0].message.content)

print(response.choices[1].message.content)

print(response.choices[2].message.content)
```

Expected output:

```text
roll_dice
current_time
generate_password
```

Your original planner extracts only the first choice because it uses index `[0]`.

This example demonstrates list indexing. It does not mean that your original API request normally produces three choices.

### Additional practice — Missing text

```python
response = Response(
    [
        Choice(
            Message(None)
        )
    ]
)

action = response.choices[0].message.content.strip()
```

Expected error:

```text
AttributeError: 'NoneType' object has no attribute 'strip'
```

Why does this happen?

Because:

```python
response.choices[0].message.content
```

returns:

```python
None
```

And `None` does not have a `.strip()` method.

The actual Chat Completions response schema permits nullable message content.

Your original planner assumes that the response contains a first choice with string-valued message content.

We will discuss defensive handling of these cases in our limitations section.

---

## 32. Understanding the final `return` statement

The last line of your planner is:

```python
return response.choices[0].message.content.strip()
```

After extracting and cleaning the model's generated text, Python returns the string to the caller.

Recall where the planner is called.

Inside `loop.py`:

```python
action = planner(state, tools)
```

Suppose the planner returns:

```python
"roll_dice"
```

The returned value is assigned to the local variable:

```python
action
```

inside `loop.py`.

### Complete function relationship

```text
loop.py

action = planner(state, tools)
              │
              ▼
          planner.py
              │
              ▼
       Build tool descriptions
              │
              ▼
       Generate dynamic prompt
              │
              ▼
          Call LLM API
              │
              ▼
       Extract response text
              │
              ▼
        Apply .strip()
              │
              ▼
       return "roll_dice"
              │
              ▼
           loop.py

action = "roll_dice"
```

What happens next is not controlled by the planner.

The execution loop evaluates:

```python
if action == "FINISH":
```

If the action is not `FINISH`, the loop passes it to the executor.

**The planner proposes the next action. The agent loop controls what happens with that action.**

---

# Part 5 — Understanding observation-based planning in Agentic AI

## 33. How the planner makes different decisions during different iterations

We have now understood the individual Python expressions in `planner.py`.

Our next objective is to understand how these expressions work together to implement dynamic decision-making.

Consider the following user request:

```text
Roll a dice and tell me the current time.
```

We will simulate three planner calls.

The available tools remain the same throughout the example, but the agent's state changes after each completed tool execution.

---

### Iteration 1 — No actions have been executed

The initial state is:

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

Your planner is called:

```python
action = planner(state, tools)
```

Inside the planner:

```python
tool_descriptions = build_tool_descriptions(tools)
```

Python builds the available tool descriptions.

Then, the dynamic prompt is generated.

### Complete prompt sent to the LLM during the first iteration

```text
You are an AI Planner.

Your job is to decide ONLY the next action.

User Request:
Roll a dice and tell me the current time.

Completed Actions:
[]

Previous Observations:
[]

Available Tools:

Tool:
current_time

Description:
Return the current date and time.

----------------------------

Tool:
roll_dice

Description:
Roll a six-sided dice.

----------------------------

Tool:
generate_password

Description:
Generate a secure password.

----------------------------

Rules:

1. Choose only ONE next action.
2. Never repeat an action that has already been completed.
3. Use the observations to decide what is still required.
4. If the user's request has been completely satisfied, return FINISH.
5. Return ONLY the tool name or FINISH.
6. Do not explain your answer.

Next Action:
```

The model receives information indicating that two operations are requested and neither has been performed yet.

One possible model response is:

```text
roll_dice
```

The planner returns:

```python
"roll_dice"
```

The agent loop receives that action.

The executor executes the selected tool.

Suppose the observation is:

```python
"4"
```

The agent loop updates the state.

---

### Iteration 2 — One action has been completed

The updated state is:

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

The agent loop calls the planner again.

```python
action = planner(state, tools)
```

Notice that this is exactly the same function call as before.

However, the contents of `state` have changed.

Consequently, the generated prompt also changes.

### Updated dynamic sections of the prompt

```text
User Request:
Roll a dice and tell me the current time.

Completed Actions:
['roll_dice']

Previous Observations:
[{'step': 0, 'action': 'roll_dice', 'observation': '4'}]
```

The available tool descriptions and six rules remain the same.

The model now has information indicating that the dice-rolling task has been performed but the time has not yet been retrieved.

One possible response is:

```python
"current_time"
```

The executor executes the tool.

Suppose the observation is:

```python
"13-12-2026 10:35:00"
```

This is a simulated time result for learning purposes.

The agent loop records the observation and increases the execution counter.

---

### Iteration 3 — Both requested operations have been completed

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

The planner is called for the third time.

```python
action = planner(state, tools)
```

### Updated dynamic sections of the prompt

```text
User Request:
Roll a dice and tell me the current time.

Completed Actions:
['roll_dice', 'current_time']

Previous Observations:
[{'step': 0, 'action': 'roll_dice', 'observation': '4'}, {'step': 1, 'action': 'current_time', 'observation': '13-12-2026 10:35:00'}]
```

Both requested operations have corresponding recorded results.

The planner is expected to select:

```python
"FINISH"
```

The agent loop receives this string.

```python
if action == "FINISH":

    answer = format_answer(state)

    finish(state, answer)

    break
```

The execution process enters its final answer generation stage.

### Complete execution table

| Planner call | Current step | Completed actions before planning | Selected action |
|---:|---:|---|---|
| 1 | 0 | None | `roll_dice` |
| 2 | 1 | `roll_dice` | `current_time` |
| 3 | 2 | `roll_dice`, `current_time` | `FINISH` |

### Important observation

The Python function remains the same.

```python
planner(state, tools)
```

However, the model receives different information during each call.

This is why the planner can produce different decisions as execution progresses.

**The function does not need to change because its input changes dynamically.**

---

## 34. Interactive observation-based planning simulator

Use the following simulator to understand how the current state influences the next decision.

**Dynamic planner simulator**

### Call 1 of 3

Dynamic prompt information

```text
User Request:
Roll a dice and tell me the current time.

Completed Actions:
[]

Previous Observations:
[]

Available Tools:
current_time, roll_dice, generate_password
             │
             ▼
LLM Planner
Evaluates the supplied context
             │
             ▼
Selected action
roll_dice
```

Neither requested operation has been recorded. Selecting roll_dice is one possible first action.

| Current execution step | Recorded observations |
|---:|---:|
| 0 | 0 |

### Call 2 of 3

Dynamic prompt information

```text
User Request:
Roll a dice and tell me the current time.

Completed Actions:
['roll_dice']

Previous Observations:
[{'step': 0, 'action': 'roll_dice', 'observation': '4'}]

Available Tools:
current_time, roll_dice, generate_password
             │
             ▼
LLM Planner
Evaluates the supplied context
             │
             ▼
Selected action
current_time
```

The dice result has been recorded. The time is still required.

| Current execution step | Recorded observations |
|---:|---:|
| 1 | 1 |

### Call 3 of 3

Dynamic prompt information

```text
User Request:
Roll a dice and tell me the current time.

Completed Actions:
['roll_dice', 'current_time']

Previous Observations:
[{'step': 0, 'action': 'roll_dice', 'observation': '4'}, {'step': 1, 'action': 'current_time', 'observation': '13-12-2026 10:35:00'}]

Available Tools:
current_time, roll_dice, generate_password
             │
             ▼
LLM Planner
Evaluates the supplied context
             │
             ▼
Selected action
FINISH
```

Both requested operations have corresponding observations. No additional tool is required in this example.

| Current execution step | Recorded observations |
|---:|---:|
| 2 | 2 |

The decisions and tool results are predefined teaching examples, not live LLM responses.

### Fundamental concept

Your agent does not need to know its complete execution sequence before it begins.

It can determine its next action after receiving additional information from the environment.

This is one of the fundamental characteristics of agentic execution.

---

## 35. Does the LLM automatically remember previous planner calls?

This is an extremely important question.

Consider your original API request.

```python
response = client.chat.completions.create(
    model=os.getenv("MODEL"),
    messages=[
        {
            "role": "system",
            "content": "You are an AI planner."
        },
        {
            "role": "user",
            "content": prompt
        }
    ]
)
```

Notice that each call creates a new `messages` list containing two messages.

Your code does not explicitly include previous assistant messages as a conversation history.

Instead, it reconstructs the necessary context using:

```python
state["user_request"]

state["actions"]

state["observations"]
```

Therefore, the model is informed about previous execution through the dynamically constructed prompt.

### Mental diagram

```text
First API Call
      │
      ▼
Initial prompt
      │
      ▼
Model selects action
      │
      ▼
Application executes action
      │
      ▼
Application records observation
      │
      ▼
Updated state dictionary
      │
      ▼
Second API Call
      │
      ▼
New prompt containing previous results
```

### What would happen without state-based context?

Suppose every planner call contained only:

```python
prompt = f"""
User Request:
{state["user_request"]}

Available Tools:
{tool_descriptions}
"""
```

The planner would not be explicitly informed which tools had already been executed or what those tools returned.

It could repeatedly select the same action.

### Important distinctions

| Concept | Implemented in your project? |
|---|---|
| Working memory during a single agent run | Yes |
| Previous actions recorded in state | Yes |
| Previous observations recorded in state | Yes |
| Dynamic reconstruction of LLM context | Yes |
| Persistent memory across separate application runs | No |
| Full conversational message history | No |
| Vector database-based memory | No |

Your state dictionary provides application-managed working memory during the agent's execution.

This is not the same as the model independently remembering previous API calls.

---

## 36. Agentic AI — Deterministic logic vs. LLM-based decisions

This distinction will help you understand which parts of an agent should be implemented using Python and which parts can be delegated to an LLM.

### Deterministic Python logic

Consider:

```python
def planner(state):

    if "roll_dice" not in state["actions"]:

        return "roll_dice"

    if "current_time" not in state["actions"]:

        return "current_time"

    return "FINISH"
```

This function follows explicitly programmed conditions.

For the same state, it returns the same action.

However, it does not understand the user's natural-language request.

Even if the user requests only the current time, this particular implementation would still execute the dice tool first.

### LLM-based planning

Your original planner instead constructs a prompt containing the user's request, execution history, and available tool descriptions.

The LLM determines which action is appropriate.

| Deterministic planner | LLM-based planner |
|---|---|
| Uses predefined conditions | Uses model-based decision-making |
| Follows explicitly programmed logic | Can adapt decisions to natural-language requests |
| Predictable for identical inputs | May produce different outputs |
| Requires explicit rules for different situations | Can interpret situations beyond hardcoded cases |
| Easier to test exhaustively | Requires evaluation and validation |

### Which approach should an agent use?

Reliable Agentic AI applications frequently combine both approaches.

```text
LLM
 │
 └── Proposes a suitable action
             │
             ▼
       Python logic
             │
             ├── Validate the action
             ├── Check permissions
             ├── Check execution limits
             └── Control tool execution
```

You do not need an LLM to perform every operation inside an AI agent.

For example:

```python
if action == "FINISH":
```

is ordinary deterministic Python logic.

The LLM selects the action, but Python controls the execution branch.

This separation is one of the most important ideas to remember when designing reliable AI agents.

---

# Part 6 — Jupyter Notebook practical implementation

## 37. Building and testing a planner without making live API calls

We have practiced the individual Python concepts.

Now we will connect those concepts and test the behavior of your actual planner using simulated LLM responses.

This exercise will help you understand:

- How the planner prepares the prompt.
- How different execution states change the prompt.
- How the LLM response is represented as an object.
- How the selected action is extracted.
- How the planner communicates with the agent loop.

We will reuse your original `planner.py` and `state.py` files.

### Recommended folder structure

```text
Agentic_AI_Loop/
│
├── server.py
├── mcp_client.py
├── state.py
├── planner.py
├── executor.py
├── loop.py
├── runner.py
├── .env
│
└── phase_3_planner_practice.ipynb
```

The notebook must be able to import your existing project modules.

Because your original `planner.py` initializes its OpenAI client when imported, your original environment configuration and required packages must be available.

However, the following exercise replaces that client with a mock during testing, so it does not send requests to the actual LLM API.

---

### Integration Cell 1 — Import the required functions

```python
import planner as planner_module

from state import (
    create_state,
    add_action,
    record_observation,
    next_step
)

from types import SimpleNamespace

from unittest.mock import patch
```

### Understanding the new import expressions

```python
import planner as planner_module
```

Imports the entire `planner.py` module and gives it the name `planner_module`.

We can now access its functions using:

```python
planner_module.build_tool_descriptions
```

and:

```python
planner_module.planner
```

This also allows us to temporarily replace its API client during testing.

```python
from types import SimpleNamespace
```

Imports a Python class that allows us to create simple objects with attributes.

For example:

```python
student = SimpleNamespace(
    name="Ahmed",
    age=25
)

print(student.name)

print(student.age)
```

Expected output:

```text
Ahmed
25
```

This provides a convenient alternative to manually defining small classes when we only need objects containing attributes.

```python
from unittest.mock import patch
```

Imports a Python testing utility that allows us to temporarily replace an object's attribute with a simulated implementation.

We will use it to replace the original LLM client.

---

### Integration Cell 2 — Create simulated tool objects

```python
tools = [
    SimpleNamespace(
        name="current_time",
        description="Return the current date and time."
    ),
    SimpleNamespace(
        name="roll_dice",
        description="Roll a six-sided dice."
    ),
    SimpleNamespace(
        name="generate_password",
        description="Generate a secure password."
    )
]
```

Each `SimpleNamespace` object exposes the attributes required by your original function.

```python
tool.name

tool.description
```

### Verify the objects

```python
for tool in tools:

    print(tool.name)
```

Expected output:

```text
current_time
roll_dice
generate_password
```

---

### Integration Cell 3 — Execute the original description builder

```python
tool_descriptions = (
    planner_module.build_tool_descriptions(tools)
)

print(tool_descriptions)
```

Expected output:

```text

Tool:
current_time

Description:
Return the current date and time.

----------------------------

Tool:
roll_dice

Description:
Roll a six-sided dice.

----------------------------

Tool:
generate_password

Description:
Generate a secure password.

----------------------------

```

Notice that we are executing the original function rather than rewriting its implementation.

---

### Integration Cell 4 — Create simulated LLM responses

```python
responses = iter(
    [
        "\nroll_dice\n",
        "  current_time  ",
        "\nFINISH\n"
    ]
)

captured_prompts = []
```

### Understanding `iter()`

The built-in Python `iter()` function creates an iterator.

An iterator allows us to retrieve elements one at a time.

Consider:

```python
numbers = iter([10, 20, 30])

print(next(numbers))

print(next(numbers))

print(next(numbers))
```

Expected output:

```text
10
20
30
```

Every call to:

```python
next(numbers)
```

retrieves the next available element.

### Why are we using an iterator?

Because we want to simulate three different responses from the LLM.

| Mock API call | Simulated response |
|---:|---|
| 1 | `"\nroll_dice\n"` |
| 2 | `"  current_time  "` |
| 3 | `"\nFINISH\n"` |

These are predefined responses for testing.

They are not generated by artificial intelligence.

The leading and trailing whitespace is intentional because we also want to test your original `.strip()` logic.

### Understanding `captured_prompts`

```python
captured_prompts = []
```

Creates an empty list that will store the prompts prepared by your planner during each simulated API call.

This allows us to examine exactly what information would have been sent to the model.

---

### Integration Cell 5 — Create a simulated API method

```python
def mock_create(model, messages):

    captured_prompts.append(
        messages[1]["content"]
    )

    selected_action = next(responses)

    return SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(
                    content=selected_action
                )
            )
        ]
    )
```

This is the most important function in our testing setup.

### Line-by-line explanation

```python
def mock_create(model, messages):
```

Defines a simulated version of the API method.

Your original planner supplies two keyword arguments:

```python
model=os.getenv("MODEL")

messages=[...]
```

Our mock function accepts those same arguments.

```python
captured_prompts.append(
    messages[1]["content"]
)
```

Retrieves the second message from the messages list.

Recall:

```python
messages[0]
```

contains the system message.

```python
messages[1]
```

contains the user-role message, which holds the complete dynamic planning prompt.

The expression:

```python
messages[1]["content"]
```

extracts that prompt.

It then appends the prompt to our tracking list.

```python
selected_action = next(responses)
```

Retrieves the next predefined response from the iterator.

During the first call, this returns:

```python
"\nroll_dice\n"
```

During the second call:

```python
"  current_time  "
```

During the third call:

```python
"\nFINISH\n"
```

Finally:

```python
return SimpleNamespace(
    choices=[
        SimpleNamespace(
            message=SimpleNamespace(
                content=selected_action
            )
        )
    ]
)
```

Creates a simulated response object with exactly the attribute hierarchy required by your original planner.

### Mental diagram

```text
Simulated API Response
│
└── choices
    │
    └── Index 0
        │
        └── message
            │
            └── content
                │
                └── selected_action
```

Because this object has the expected structure, your original code can execute:

```python
response.choices[0].message.content.strip()
```

without requiring a real LLM response.

---

### Integration Cell 6 — Create a simulated LLM client

```python
mock_client = SimpleNamespace(
    chat=SimpleNamespace(
        completions=SimpleNamespace(
            create=mock_create
        )
    )
)
```

This expression creates nested objects.

The structure is:

```text
mock_client
│
└── chat
    │
    └── completions
        │
        └── create
            │
            └── mock_create function
```

Now the following expression:

```python
mock_client.chat.completions.create
```

refers to our simulated function.

This means that when your planner calls:

```python
client.chat.completions.create(
    model=os.getenv("MODEL"),
    messages=[...]
)
```

we can make it execute our mock function instead of the actual API method.

### Important Python concept — Functions are objects

Notice that we wrote:

```python
create=mock_create
```

We did not write:

```python
create=mock_create()
```

We are storing the function itself as an attribute.

We are not executing it during object creation.

This concept will receive much more attention when we study `runner.py` in Phase 5.

---

### Integration Cell 7 — Test three planner decisions

```python
state = create_state(
    "Roll a dice and tell me the current time."
)

with patch.object(
    planner_module,
    "client",
    mock_client
):

    action = planner_module.planner(
        state,
        tools
    )

    print("First Action:", action)

    add_action(state, action)

    record_observation(
        state,
        action,
        "4"
    )

    next_step(state)


    action = planner_module.planner(
        state,
        tools
    )

    print("Second Action:", action)

    add_action(state, action)

    record_observation(
        state,
        action,
        "13-12-2026 10:35:00"
    )

    next_step(state)


    action = planner_module.planner(
        state,
        tools
    )

    print("Third Action:", action)
```

### Expected output

```text
First Action: roll_dice
Second Action: current_time
Third Action: FINISH
```

### Understanding `with patch.object()`

```python
with patch.object(
    planner_module,
    "client",
    mock_client
):
```

Temporarily replaces the `client` attribute inside your `planner.py` module with the simulated client.

Inside this block:

```python
planner_module.planner(state, tools)
```

uses our simulated API implementation.

When execution leaves the `with` block, the original client is restored automatically.

### Complete execution process

```text
Original planner.py
         │
         ▼
Temporarily replace LLM client
         │
         ▼
Generate actual planner prompt
         │
         ▼
Call simulated API method
         │
         ▼
Receive predefined response
         │
         ▼
Execute original response extraction
         │
         ▼
Update state
         │
         ▼
Repeat planner call
```

### Important clarification

This exercise tests the original planner's Python behavior, including prompt generation and response extraction.

It does not test the intelligence or decision-making accuracy of an actual LLM because the mock responses are predefined.

Also, we have manually recorded observations instead of executing actual MCP tools.

---

## 38. Inspecting and verifying dynamically generated prompts

Because our simulated API method contains:

```python
captured_prompts.append(
    messages[1]["content"]
)
```

we can inspect the exact prompt produced during each call.

### Integration Cell 8 — Print all captured prompts

```python
for index, prompt in enumerate(
    captured_prompts,
    start=1
):

    print(f"\nPLANNER CALL {index}")

    print("=" * 50)

    print(prompt)
```

This prints all three complete prompts.

Pay particular attention to the differences in these two sections:

```text
Completed Actions:
```

and:

```text
Previous Observations:
```

### Understanding `enumerate()`

```python
enumerate(
    captured_prompts,
    start=1
)
```

provides both the current prompt and a counter starting from one.

### Understanding string multiplication

```python
print("=" * 50)
```

Creates a string containing fifty equal-sign characters.

This is a useful technique for separating large debugging outputs.

### Integration Cell 9 — Verify prompt generation using assertions

```python
assert len(captured_prompts) == 3

assert "Completed Actions:\n[]" in (
    captured_prompts[0]
)

assert "Completed Actions:\n['roll_dice']" in (
    captured_prompts[1]
)

assert "'observation': '4'" in (
    captured_prompts[1]
)

assert (
    "Completed Actions:\n"
    "['roll_dice', 'current_time']"
) in captured_prompts[2]

assert state["current_step"] == 2

assert action == "FINISH"

print("Planner integration test passed.")
```

### Expected output

```text
Planner integration test passed.
```

### Understanding the important Python expressions

```python
assert len(captured_prompts) == 3
```

Verifies that three prompts were generated.

```python
assert "Completed Actions:\n[]" in captured_prompts[0]
```

Checks whether the first generated prompt contains an empty action history.

```python
assert "'observation': '4'" in captured_prompts[1]
```

Checks whether the second prompt contains the recorded result of the first action.

This is a very important test.

It verifies that information recorded in the state is actually reaching the model's input.

### What have we verified?

| Verification | Expected behavior |
|---|---|
| Description builder | Includes the available tools |
| Dynamic prompt | Includes the current state |
| First planner call | Contains no completed actions |
| Second planner call | Contains the first action and observation |
| Third planner call | Contains both completed actions |
| `.strip()` | Removes unwanted surrounding whitespace |
| Returned completion signal | Exactly `"FINISH"` |

If you want to repeat Integration Cell 7, recreate the `responses` iterator and clear `captured_prompts` first by rerunning Cell 4. An exhausted iterator cannot provide additional responses.

---

# Part 7 — Relationship between `planner.py`, Agentic AI, and LangGraph

## 39. How your planner relates to a LangGraph node

Your current project implements the decision-making mechanism manually.

```python
action = planner(state, tools)
```

LangGraph allows you to organize application responsibilities into nodes connected through graph edges.

A node can receive state, perform an operation, and return state updates. Conditional edges can determine which node should execute next. [Original source reference: turn997993view1]

Your planner performs a responsibility that could be incorporated into a planner or agent node.

### Conceptual comparison

```text
Your Python agent                       LangGraph agent

State dictionary                        Graph state
        ↓                                   ↓
planner(state, tools)                   Planner or agent node
        ↓                                   ↓
LLM API call                            LLM invocation
        ↓                                   ↓
Selected action string                  State or message update
        ↓                                   ↓
if action == FINISH                     Conditional routing
        ↓                                   ↓
Execute or finish                       Tool or answer node
```

### Example — Adapting your planner into a conceptual node

```python
def planner_node(state):

    action = planner(
        state,
        tools
    )

    return {
        "selected_action": action
    }
```

### Line-by-line explanation

```python
def planner_node(state):
```

Defines a function that receives the graph state.

```python
action = planner(
    state,
    tools
)
```

Reuses your existing planner function.

```python
return {
    "selected_action": action
}
```

Returns a dictionary representing a proposed graph state update.

### Difference from your original planner

Your original planner returns:

```python
"roll_dice"
```

The conceptual graph node returns:

```python
{
    "selected_action": "roll_dice"
}
```

The latter format makes the selected action available as part of the graph state.

This is an illustrative adapter, not a complete runnable LangGraph application. It assumes that the original planner and tools are available, and that the graph state schema includes `selected_action` and the other required fields.

---

## 40. Understanding conditional routing in LangGraph using Python

Conditional routing determines what should happen after a node completes its responsibility.

You already implement a form of conditional routing in your original project.

```python
if action == "FINISH":

    answer = format_answer(state)

    finish(state, answer)

    break
```

The decision determines whether the application executes another tool or generates its final answer.

### Jupyter Notebook example — Create a routing function

```python
def route_next(state):

    if state["selected_action"] == "FINISH":

        return "final_answer_node"

    return "tool_node"
```

### Scenario 1 — Execute a tool

```python
state = {
    "selected_action": "roll_dice"
}

print(route_next(state))
```

Expected output:

```text
tool_node
```

### Scenario 2 — Generate the final answer

```python
state = {
    "selected_action": "FINISH"
}

print(route_next(state))
```

Expected output:

```text
final_answer_node
```

### Internal execution table

| Selected action | Condition result | Returned destination |
|---|---|---|
| `"roll_dice"` | `False` | `tool_node` |
| `"current_time"` | `False` | `tool_node` |
| `"generate_password"` | `False` | `tool_node` |
| `"FINISH"` | `True` | `final_answer_node` |

### Interactive conditional routing explorer

**From planner decision to graph routing**

| Planner-selected action | `state["selected_action"] == "FINISH"` | Tool node | Final answer node |
|---|---|---|---|
| roll_dice | False | Selected path | Not selected |
| current_time | False | Selected path | Not selected |
| generate_password | False | Selected path | Not selected |
| FINISH | True | Not selected | Selected path |

```text
                  Planner node
                       │
                       ▼
  state["selected_action"] == "FINISH"
             │                 │
           False              True
             │                 │
             ▼                 ▼
         Tool node       Final answer node
             │                 │
             ▼                 ▼
Execute → Update state   Generate answer → END
       → Planner
```

### Conceptual LangGraph configuration

LangGraph provides `add_conditional_edges()` for connecting a node to subsequent destinations based on a routing function. [Original source reference: turn331458view2]

For example:

```python
builder.add_conditional_edges(
    "planner_node",
    route_next,
    {
        "tool_node": "tool_node",
        "final_answer_node": "final_answer_node"
    }
)
```

The routing function determines which branch is selected.

This code is a conceptual fragment. A complete implementation would also define the graph state, register the nodes, configure the remaining edges, and compile the graph.

### Complete conceptual graph

```text
                    START
                      │
                      ▼
               Planner Node ◄───────────┐
                      │                  │
                      ▼                  │
              Conditional Routing       │
                │           │            │
            Tool name     FINISH         │
                │           │            │
                ▼           ▼            │
            Tool Node    Answer Node     │
                │           │            │
                ▼           ▼            │
          Update State     END           │
                │                        │
                └────────────────────────┘
```

This demonstrates how the decision-making logic you are learning through ordinary Python relates to graph-based execution.

---

## 41. Text-based action selection vs. structured tool calling

This is one of the most important architectural differences between your current implementation and many LangChain or LangGraph agents.

### Approach 1 — Your current text-based planner

Your model receives a textual description of the tools.

```text
Tool:
roll_dice

Description:
Roll a six-sided dice.
```

It is instructed to return:

```text
roll_dice
```

Your application extracts that string:

```python
action = response.choices[0].message.content.strip()
```

and passes it to the executor.

### Approach 2 — Structured tool calling

In a structured tool-calling architecture, a supported model can receive formal tool definitions containing names, descriptions, and argument schemas.

The model can then produce a structured request identifying the desired tool and its arguments.

A conceptual LangChain tool-call representation might look like:

```python
{
    "name": "generate_password",
    "args": {
        "length": 20
    },
    "id": "call_001",
    "type": "tool_call"
}
```

Unlike a plain tool name, this structure also communicates which arguments should be supplied.

LangChain provides tool-binding functionality for compatible models, which can expose structured tool-call requests to the application. [Original source reference: turn997993view0]

### Comparison

| Feature | Your current planner | Structured tool calling |
|---|---|---|
| Tool definitions | Formatted text | Structured definitions |
| Model output | Tool name string | Structured tool-call request |
| Tool arguments | Not extracted | Can be included |
| Tool-call identifier | Not implemented | Can be included |
| Response extraction | `.message.content.strip()` | Tool-call fields |
| Execution | Custom executor | Custom executor or framework tool node |
| Termination | `"FINISH"` string | Custom routing or absence of tool calls in suitable designs |

### Why is structured tool calling useful?

Consider your existing MCP tool:

```python
def generate_password(length: int = 12):
```

Suppose the user requests:

```text
Generate a password containing 20 characters.
```

Your original planner may select:

```python
"generate_password"
```

However, your current architecture returns only the tool name.

It does not return:

```python
{"length": 20}
```

Therefore, your executor calls the tool without explicitly supplying the requested length, and the server uses its default value.

Structured tool calling can help communicate both the action and its arguments.

However, the application must still validate the requested arguments and execute the tool. Structured tool calling does not remove the need for reliable application logic.

### Fundamental distinction

```text
Text-based action selection:

"generate_password"
          │
          ▼
Execute tool with available defaults
```

```text
Structured tool calling:

Tool name: generate_password
Arguments: {"length": 20}
          │
          ▼
Validate arguments
          │
          ▼
Execute tool using requested length
```

We are not changing your original planner at this stage.

Our objective is to understand the architectural difference before implementing more advanced agent designs.

---

## 42. Relationship with ReAct-style Agentic AI

ReAct-style agents combine model-based reasoning or decision-making with actions and observations from the environment.

Your project follows a simplified pattern related to this architecture.

```text
Decide
   ↓
Act
   ↓
Observe
   ↓
Update State
   ↓
Decide Again
```

### Mapping the responsibilities

| Stage | Your implementation |
|---|---|
| Receive objective | `runner.py` |
| Prepare decision context | `planner.py` |
| Decide next action | LLM called by `planner()` |
| Perform action | `executor.py` and MCP |
| Receive observation | `execute_action()` |
| Maintain execution history | `state.py` |
| Repeat execution | `loop.py` |
| Generate final answer | `format_answer()` |

Your planner does not expose a reasoning trace. It is instructed to return only the selected action.

Therefore, your implementation is best understood as a simplified iterative agent with a ReAct-like plan-act-observe cycle, rather than a complete reproduction of the original ReAct methodology.

### Relationship with RAG

Consider a more advanced agent containing the following tools:

```text
rewrite_query

retrieve_documents

rerank_documents

search_database
```

A planner could select different tools depending on the request and previous retrieval results.

For example:

```text
User asks a technical question
              │
              ▼
        Retrieve Documents
              │
              ▼
       Observation received
              │
       ┌──────┴──────┐
       │             │
 Weak results    Useful results
       │             │
       ▼             ▼
 Rewrite query   Generate answer
       │
       ▼
 Retrieve again
```

This would require an architecture that permits repeated retrieval when appropriate.

Your current planner's rule against repeating completed actions would need reconsideration for such an advanced workflow.

This is why understanding the planning mechanism is more valuable than simply memorizing the specific tools in your current project.

---

# Part 8 — Planner limitations and defensive Python logic

## 43. What happens when the LLM returns an invalid action?

Suppose the planner returns:

```python
"search_internet"
```

Your actual MCP server provides:

```python
"current_time"

"roll_dice"

"generate_password"
```

The returned action does not match any available tool.

Your current planner does not validate it.

Your current loop checks only whether the action equals `"FINISH"` before passing it to the executor.

The MCP tool call could therefore fail because the selected tool does not exist.

### Additional Python example — Validate a selected action

```python
available_tool_names = [
    tool.name
    for tool in tools
]

action = "search_internet"

if (
    action != "FINISH"
    and action not in available_tool_names
):

    print("Invalid action.")

else:

    print("Valid action.")
```

### Expected output

```text
Invalid action.
```

### Understanding the list comprehension

```python
available_tool_names = [
    tool.name
    for tool in tools
]
```

Produces:

```python
[
    "current_time",
    "roll_dice",
    "generate_password"
]
```

### Understanding the Boolean condition

```python
action != "FINISH"
```

Checks whether the action is different from the special completion signal.

```python
action not in available_tool_names
```

Checks whether the selected action is absent from the collection of permitted tool names.

Both conditions must be true for the action to be considered invalid in this example.

### Execution table

| Selected action | Different from FINISH? | Not in available tools? | Invalid? |
|---|---|---|---|
| `"roll_dice"` | True | False | No |
| `"current_time"` | True | False | No |
| `"search_internet"` | True | True | Yes |
| `"FINISH"` | False | Not evaluated | No |
| `""` | True | True | Yes |

Notice that Python uses short-circuit evaluation with the `and` operator.

When the action is `"FINISH"`, the first condition is false, so the second condition does not need to be evaluated.

---

## 44. Creating a reusable action validation function

We can organize the validation logic into a separate function.

```python
def validate_action(action, tools):

    available_names = [
        tool.name
        for tool in tools
    ]

    if action == "FINISH":

        return True

    if action in available_names:

        return True

    return False
```

### Practice code

```python
test_actions = [
    "roll_dice",
    "current_time",
    "search_internet",
    "FINISH",
    "finish",
    ""
]

for action in test_actions:

    print(
        repr(action),
        "=>",
        validate_action(action, tools)
    )
```

### Expected output

```text
'roll_dice' => True
'current_time' => True
'search_internet' => False
'FINISH' => True
'finish' => False
'' => False
```

### Alternative concise implementation

```python
def validate_action(action, tools):

    available_names = [
        tool.name
        for tool in tools
    ]

    return (
        action == "FINISH"
        or action in available_names
    )
```

Both implementations perform the same membership validation for these example inputs.

### Agentic AI relationship

This type of validation creates a boundary between model-generated decisions and actual application execution.

```text
LLM proposes action
        │
        ▼
Python validates action
        │
   ┌────┴────┐
   │         │
 Valid     Invalid
   │         │
   ▼         ▼
Execute    Reject or recover
```

However, a valid tool name does not necessarily mean that executing the tool is appropriate, authorized, or relevant to the user's request.

Additional validation may still be necessary.

---

## 45. Important limitations of your original `planner.py`

Your planner is an excellent learning implementation because it clearly demonstrates dynamic prompt construction and iterative LLM-based decision-making.

However, it is not yet a production-ready planner.

| Limitation | Explanation |
|---|---|
| Invalid action names | No programmatic validation of returned tool names |
| Repeated actions | Prevention relies on prompt instructions |
| Tool arguments | The planner returns only a tool name |
| Empty response | Whitespace-only responses can become an empty string |
| Missing message content | `.strip()` can fail if content is `None` |
| Missing choices | Index `[0]` can fail if the choices list is empty |
| Premature completion | The model may return `FINISH` before the task is satisfied |
| Tool result interpretation | The model may misunderstand observations |
| Execution budget awareness | The prompt does not include `current_step` or `max_steps` |
| Context growth | Observations accumulate as execution progresses |
| Synchronous API call | Can block the asynchronous execution environment |
| Prompt injection | Untrusted user input or tool results can influence planning |
| Sensitive information | Tool observations may contain confidential data |

### A particularly important limitation in your current project

Your `generate_password` tool can generate passwords.

If those passwords are recorded in the observations list, they are subsequently included in the planner prompt and potentially in the final answer generation prompt.

Consequently, actual passwords could be transmitted to the configured external LLM provider.

For a learning project, use simulated password values. A production password-generation application should avoid unnecessarily transmitting generated secrets to an LLM.

### Execution budget awareness

Although your state contains:

```python
state["current_step"]

state["max_steps"]
```

your planner does not include these fields in its prompt.

The execution loop independently enforces the maximum-step restriction using:

```python
while can_continue(state):
```

This creates an important distinction.

The planner decides whether the task appears complete.

The loop enforces whether another execution iteration is permitted.

If the maximum number of tool execution steps is reached before the planner returns `FINISH`, your current loop can terminate without generating a final answer.

We will examine this behavior in detail when we study `loop.py` in Phase 4.

---

# Part 9 — Practice exercises and knowledge assessment

## 46. Additional Python practice exercises

Try these exercises in your Jupyter Notebook to strengthen your understanding of the important Python logic behind `planner.py`.

| No. | Exercise | Python concept |
|---:|---|---|
| 1 | Create a `Tool` class with name, description, and category attributes. | Classes and objects |
| 2 | Create a list of five tool objects and print each object's attributes. | `for` loops |
| 3 | Build a multiline string containing all five tool descriptions using `+=`. | String accumulation |
| 4 | Replace `+=` with `=` and observe the difference in the result. | Assignment |
| 5 | Build the same description string using list comprehension and `join()`. | List comprehension |
| 6 | Extract only the names of tools belonging to a particular category. | Conditional filtering |
| 7 | Filter tools that are not present in the completed actions list. | Membership checking |
| 8 | Construct a dynamic prompt using the user request, actions, and observations. | Multiline f-strings |
| 9 | Update the state dictionary and regenerate the prompt. | Dynamic context |
| 10 | Create simulated response objects and extract their nested content. | Nested attribute access |
| 11 | Clean several simulated model responses using `.strip()`. | String methods |
| 12 | Create a function that validates selected tool names and the `FINISH` signal. | Boolean logic |
| 13 | Implement a deterministic planner using state and conditional statements. | Functions and conditions |
| 14 | Build a simulated API client that captures prompts and returns predefined responses. | Objects and function references |
| 15 | Create a routing function that selects either a tool node or a final answer node. | Conditional routing |
| 16 | Use assertions to verify that recorded observations appear in subsequent prompts. | Automated testing |

**Study solutions to all 16 practice exercises**

> Teach me the solutions to all 16 Phase 3 planner.py Python practice exercises with complete beginner-friendly line-by-line explanations, Jupyter Notebook code, expected outputs, internal execution tables, mental diagrams, and Agentic AI and LangGraph relationships.

---

## 47. Phase 3 — Knowledge assessment

Test your understanding before proceeding to the most important file in our project, `loop.py`.

### Planner knowledge assessment

#### 1. What is the primary responsibility of planner.py?

- A. Execute MCP tools
- B. Decide the next action
- C. Record observations
- D. Maintain the step counter

**Correct answer: Decide the next action**

The planner prepares context and requests the next action from the LLM.

#### 2. What does build_tool_descriptions() return?

- A. A list of tool objects
- B. A dictionary
- C. One multiline string
- D. An LLM response

**Correct answer: One multiline string**

The function accumulates formatted tool descriptions into one string.

#### 3. Why do we initialize descriptions = ""?

- A. To create an empty dictionary
- B. To create an empty string accumulator
- C. To remove all available tools
- D. To initialize the LLM

**Correct answer: To create an empty string accumulator**

The empty string provides a starting value for repeated string concatenation.

#### 4. What happens if descriptions += block is replaced by descriptions = block?

- A. All blocks are accumulated
- B. The loop stops immediately
- C. Only the last block remains for a non-empty collection
- D. An exception always occurs

**Correct answer: Only the last block remains for a non-empty collection**

Assignment replaces the previous string during each iteration.

#### 5. What does tool.name access?

- A. A dictionary key
- B. An object's name attribute
- C. A list index
- D. A function's return value

**Correct answer: An object's name attribute**

The dot notation accesses the name attribute of the current tool object.

#### 6. Why is state['observations'] included in the prompt?

- A. To establish the MCP connection
- B. To provide previous tool results to the model
- C. To generate random numbers
- D. To initialize the API key

**Correct answer: To provide previous tool results to the model**

Observations provide feedback that can influence subsequent decisions.

#### 7. What is returned by response.choices[0].message.content.strip() for the content '  FINISH  '?

- A. `'  FINISH  '`
- B. `'finish'`
- C. `'FINISH'`
- D. True

**Correct answer: `'FINISH'`**

strip() removes surrounding whitespace without changing capitalization.

#### 8. Does .strip() validate whether an action is an available MCP tool?

- A. Yes
- B. No

**Correct answer: No**

Whitespace normalization and action validation are separate operations.

#### 9. Does planner.py directly execute the selected tool?

- A. Yes
- B. No

**Correct answer: No**

It returns the action to loop.py. The executor and MCP client handle execution.

#### 10. If two tool executions have been recorded and the planner returns FINISH on its third call, what is current_step?

- A. 0
- B. 1
- C. 2
- D. 3

**Correct answer: 2**

The original loop increments the counter after tool execution, not after the FINISH decision.

#### 11. Does the original planner explicitly supply a full conversation history to the LLM?

- A. Yes
- B. No

**Correct answer: No**

It reconstructs planning context from the state and creates a new messages list.

#### 12. Which LangGraph concept is most closely related to choosing between tool execution and final answer generation?

- A. Vector embeddings
- B. Document chunking
- C. Conditional routing
- D. Semantic similarity

**Correct answer: Conditional routing**

Conditional routing determines the subsequent execution path based on the current decision.

**Final score:** ___ / 12

Excellent. You understand the fundamental planner logic.

Review the explanations for the questions you answered incorrectly.

---

## 48. Phase 3 — Python programming concepts learned

| Python concept | Application in the planner |
|---|---|
| Module imports | Importing dependencies |
| Environment variables | Configuring the LLM client |
| Functions | Separating description generation and planning |
| Parameters | Receiving state and available tools |
| Local variables | Storing temporary information |
| Classes and objects | Representing tools and responses |
| Object attributes | Accessing tool names and descriptions |
| Lists | Storing multiple tool objects |
| Dictionaries | Representing state and API messages |
| Nested data structures | Representing execution history |
| `for` loops | Processing all available tools |
| Accumulator variables | Collecting formatted text |
| `+=` operator | Concatenating description strings |
| String immutability | Understanding string assignment |
| f-strings | Inserting dynamic Python values |
| Multiline strings | Constructing organized prompts |
| List comprehension | Extracting and filtering tool information |
| `enumerate()` | Iterating with counters |
| `join()` | Combining string blocks |
| List indexing | Selecting the first model response |
| Attribute chaining | Navigating nested API response objects |
| `.strip()` | Normalizing selected actions |
| Membership operators | Validating available tools |
| Boolean conditions | Controlling permitted actions |
| `return` | Passing decisions to the agent loop |
| `iter()` and `next()` | Simulating sequential API responses |
| Function references | Creating simulated API methods |
| Mocking | Testing without live API requests |
| Assertions | Verifying dynamically generated prompts |

---

## 49. Phase 3 — Agentic AI concepts learned

| Agentic AI concept | Implementation in your project |
|---|---|
| Dynamic planning | `planner(state, tools)` |
| Tool discovery integration | Passing discovered tools to the planner |
| Tool capability descriptions | `build_tool_descriptions()` |
| Context engineering | Preparing relevant state and tool information |
| Dynamic prompt generation | Multiline f-string containing state values |
| Action selection | Model-generated tool name |
| Working memory | State dictionary |
| Observation-based planning | Including previous observations in subsequent prompts |
| Incremental planning | Selecting one next action at a time |
| Feedback loop | Plan, act, observe, and replan |
| Termination decision | Model-generated `FINISH` signal |
| Output normalization | `.strip()` |
| Action validation | Additional programmatic validation examples |
| Conditional routing | Selecting execution or completion paths |
| Planner node | Conceptual LangGraph relationship |
| Structured tool calling | Alternative to text-based tool selection |
| Separation of responsibilities | Planner decides; executor executes |
| Agent reliability | Combining model decisions with deterministic Python controls |

---

## 50. Phase 3 — Final learning checklist

### Phase 3 learning objectives

0 / 19

- [ ] I understand the responsibility of planner.py.
- [ ] I understand the difference between the LLM client and MCP client.
- [ ] I understand where the discovered tools come from.
- [ ] I can explain every line of build_tool_descriptions().
- [ ] I understand the difference between tool and tools.
- [ ] I understand string accumulation using +=.
- [ ] I understand multiline f-strings and dynamic expressions.
- [ ] I can explain how state values are inserted into the prompt.
- [ ] I understand the difference between completed actions and observations.
- [ ] I understand all six planner rules.
- [ ] I understand the structure of messages sent to the LLM.
- [ ] I can explain every part of response.choices[0].message.content.strip().
- [ ] I understand normalization versus validation.
- [ ] I understand how observations influence subsequent planning.
- [ ] I understand why the model does not automatically receive previous execution history.
- [ ] I can test the planner using simulated responses.
- [ ] I understand conditional routing and planner nodes in LangGraph.
- [ ] I understand text-based action selection versus structured tool calling.
- [ ] I understand the limitations of the original planner.

All Phase 3 learning objectives completed. (When all 19 objectives are checked.)

---

# 51. Final mental model of `planner.py`

Whenever you look at the original planner code, think about these six responsibilities.

| Code | Fundamental question |
|---|---|
| `def planner(state, tools):` | What is the current situation, and what capabilities are available? |
| `build_tool_descriptions(tools)` | How can available tools be described to the model? |
| `prompt = f"""..."""` | What information does the model need to make its decision? |
| `client.chat.completions.create(...)` | How do we request a decision from the LLM? |
| `response.choices[0].message.content.strip()` | How do we extract the selected action? |
| `return ...` | How do we send that decision back to the execution engine? |

### Complete planner mental diagram

```text
                 planner(state, tools)
                          │
             ┌────────────┴────────────┐
             │                         │
             ▼                         ▼
       State dictionary          Available tools
             │                         │
             │                         ▼
             │             build_tool_descriptions()
             │                         │
             ▼                         ▼
       User request             Tool descriptions
       Completed actions               │
       Previous observations           │
             │                         │
             └────────────┬────────────┘
                          │
                          ▼
                 Dynamic LLM Prompt
                          │
                          ▼
            client.chat.completions.create()
                          │
                          ▼
                 LLM Response Object
                          │
                          ▼
                  response.choices
                          │
                          ▼
                 response.choices[0]
                          │
                          ▼
                        message
                          │
                          ▼
                        content
                          │
                          ▼
                        strip()
                          │
                          ▼
                 Selected Action String
                          │
                          ▼
                      loop.py
                   ┌──────┴──────┐
                   │             │
               Tool Name       FINISH
                   │             │
                   ▼             ▼
               Executor      Final Answer
                   │
                   ▼
               Observation
                   │
                   ▼
               Update State
                   │
                   ▼
            Call Planner Again
```

---

# 52. Phase 3 — Final learning outcome

We have now studied the complete `planner.py` file according to our approved teaching methodology.

There are four expressions that I particularly recommend practicing independently.

### Expression 1 — Iterating through objects

```python
for tool in tools:

    print(tool.name)

    print(tool.description)
```

### Expression 2 — Accumulating dynamic multiline strings

```python
descriptions = ""

for tool in tools:

    descriptions += f"""
Tool:
{tool.name}

Description:
{tool.description}
"""
```

### Expression 3 — Generating state-based prompts

```python
prompt = f"""
User Request:
{state["user_request"]}

Completed Actions:
{state["actions"]}

Previous Observations:
{state["observations"]}
"""
```

### Expression 4 — Extracting the selected action

```python
return response.choices[0].message.content.strip()
```

These four expressions represent several of the most important Python fundamentals required for building LLM-based applications.

### Verification of the teaching examples

I also programmatically checked the original function definitions from your uploaded `planner.py` using simulated LLM responses.

| Verification | Result |
|---|---|
| Original description-generation function | Passed |
| Empty tool collection | Passed |
| Multiline string generation | Passed |
| Response extraction and whitespace removal | Passed |
| Dynamic prompt changes after state updates | Passed |
| Integration with original `loop.py` and `state.py` | Passed |
| Simulated completion after two tool executions | Passed |

The verification used the original planner function definitions with a simulated API client, simulated tool results, and the original state and loop functions.

It did not call a live LLM or MCP server, and it does not establish the decision-making accuracy of your configured model. Not every standalone teaching example was independently executed.

Your original seven Python files remain unchanged.

**The fundamental responsibility of `planner.py` is to transform the user's objective, available capabilities, and accumulated execution history into the next action that the AI agent should perform.**

---

# Next Phase — Phase 4: Detailed Explanation of `loop.py`

Phase 4 will be the most important phase of our entire learning project.

We have already understood the executor and the planner.

Now we will understand how the execution engine connects these independent components into a complete stateful AI agent.

Our maximum attention will be given to the following code.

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

We will thoroughly study controlled `while` loops, Boolean logic, function references, conditional execution, `break`, mutable state, sequential asynchronous execution, execution limits, and the complete relationship between your custom Python execution engine and LangGraph's cyclic graph architecture.

### Overall learning progress

3 of 9 phases covered

- [x] Phase 1 — Complete project architecture
- [x] Phase 2 — executor.py
- [x] Phase 3 — planner.py
- [ ] **Phase 4 — loop.py (Core Agent Execution Engine)**

**Start Phase 4 — loop.py**

> Start teaching me Phase 4 — Detailed Explanation of loop.py according to our approved Updated Teaching Plan — Stateful MCP-Based Agentic AI Loop. Give maximum attention to while loops, can_continue(), Boolean logic, function passing, conditional execution, break, state transitions, sequential tool execution, multiple execution scenarios, Jupyter Notebook examples, and LangGraph cyclic execution relationships. Keep async and await explanations brief.
