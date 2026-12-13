# AI Agent with MCP — Complete Beginner-Friendly Explanation of `agent.py`

Now that your code has run successfully, it is important to understand the programming logic behind each function, why we introduced additional conditions during debugging, and how the entire AI agent works.

I will explain your **latest working code**, rather than the original version we studied previously. This includes the improvements we made during the debugging process.

Our focus will be on three major areas:

- **Python programming:** Functions, conditions, loops, list comprehension, dictionaries, strings, variables, exception handling and asynchronous programming.
- **MCP:** Connection management, dynamic tool discovery, tool selection, tool execution and result extraction.
- **Agentic AI:** LLM integration, planning, prompt engineering, output validation, factual grounding and response generation.

---

# 1. Understanding the overall architecture

Your `agent.py` file is the central orchestrator of your AI application.

An orchestrator is a component that coordinates different functions and services to complete a task.

Your agent does not implement the actual logic for rolling dice, retrieving the time or generating passwords. That logic exists inside `server.py`.

Instead, `agent.py` coordinates the LLM and MCP client.

```text
User
Roll a dice for me
        |
        v
+----------------------------------+     +------------+
| agent.py                         |     | LLM        |
| build_tool_descriptions()        |     | Ollama     |
| planner()                       |<--->| OpenAI SDK |
| generate_response()             |<--->|            |
+----------------------------------+     +------------+
        ^
        |
        v
+----------------------------------+
| mcp_client.py                    |
| connect() • discover_tools()     |
| execute_tool() • disconnect()    |
+----------------------------------+
        ^
        |
        v
+----------------------------------+
| server.py — MCP Server           |
| current_time()                   |
| roll_dice()                      |
| generate_password()              |
+----------------------------------+
```

The agent communicates with the configured LLM for decision-making and with the MCP server for actual tool execution.

## 1.1. Functions inside your agent.py

| Function | Responsibility |
|---|---|
| `build_tool_descriptions()` | Converts MCP tool objects into readable text. |
| `planner()` | Selects and validates the appropriate tool. |
| `generate_response()` | Converts the actual tool result into a human-friendly response. |
| `main()` | Coordinates the complete application. |

## 1.2. Dividing the code into learning sections

| Section | Learning objective |
|---|---|
| 1 | Understand the overall architecture |
| 2 | Import required Python packages |
| 3 | Load environment variables |
| 4 | Create the LLM client |
| 5 | Import MCP helper functions |
| 6 | Understand `build_tool_descriptions()` |
| 7 | Understand `planner()` |
| 8 | Understand `generate_response()` |
| 9 | Understand `main()` |
| 10 | Understand the application entry point |
| 11 | Complete execution simulation |
| 12 | Understand the improvements made during debugging |

---

# 2. Importing the required packages

Your code begins with:

```python
import asyncio

from openai import OpenAI
from dotenv import load_dotenv
import os
```

## 2.1. Understanding asyncio

```python
import asyncio
```

`asyncio` is a built-in Python module that provides functionality for asynchronous programming.

Your MCP client contains asynchronous functions such as:

```python
async def connect():
```

```python
async def discover_tools(client):
```

```python
async def execute_tool(client, tool_name):
```

These functions perform communication with an MCP server and may need to wait for responses.

The `asyncio` module allows your application to execute and manage asynchronous operations.

In your `agent.py`, it is used at the end:

```python
asyncio.run(main())
```

We will understand this in detail later.

## 2.2. Importing OpenAI

```python
from openai import OpenAI
```

Here, you are importing the `OpenAI` class from the OpenAI Python SDK.

| Component | Meaning |
|---|---|
| `openai` | External Python package |
| `OpenAI` | Client class |
| `client` | Object created from the class |

An important point is that the OpenAI SDK can also communicate with compatible model APIs such as Ollama.

Using this SDK does not necessarily mean that you are using an OpenAI model. The actual provider depends on your configured `BASE_URL`.

## 2.3. Importing load_dotenv

```python
from dotenv import load_dotenv
```

The `load_dotenv()` function is provided by the `python-dotenv` package.

Its purpose is to read configuration values from a `.env` file and make them available as environment variables.

## 2.4. Importing os

```python
import os
```

`os` is a built-in Python module that provides operating-system-related functionality.

In your project, you are primarily using:

```python
os.getenv()
```

The `getenv()` function retrieves the value of an environment variable.

For example:

```python
model_name = os.getenv("MODEL")

print(model_name)
```

This retrieves the configured model name.

---

# 3. Loading environment variables

```python
# Load configuration
load_dotenv()
```

The first line is a comment.

Python does not execute comments. Comments help developers understand the purpose of the code.

The second line calls the `load_dotenv()` function.

Suppose your `.env` file contains:

```env
BASE_URL=http://127.0.0.1:11434/v1
API_KEY=ollama
MODEL=your-installed-model
```

This is an illustrative configuration, not your actual `.env` file.

After calling:

```python
load_dotenv()
```

Python can retrieve these values through `os.getenv()`.

```text
.env file
BASE_URL=http://127.0.0.1:11434/v1
API_KEY=ollama
MODEL=your-installed-model
        |
        v
load_dotenv()
        |
        v
Environment variables
        |
        v
os.getenv("BASE_URL")
os.getenv("API_KEY")
os.getenv("MODEL")
```

## 3.1. Why use environment variables?

Without environment variables, you might write:

```python
client = OpenAI(
    base_url="http://127.0.0.1:11434/v1",
    api_key="ollama"
)
```

This is called hardcoding.

Instead, your project retrieves these values dynamically.

```python
client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)
```

This allows you to change your configuration without modifying the source code.

It also helps separate sensitive credentials from your application code. However, you should still exclude the `.env` file from Git using `.gitignore`.

---

# 4. Creating the LLM client

Your code:

```python
# Create AI client
client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)
```

## 4.1. Understanding the class and object

```python
OpenAI(...)
```

Creates an instance of the `OpenAI` class.

```python
client = OpenAI(...)
```

Stores that object inside the variable `client`.

Think of this object as a communication interface between your Python application and your LLM provider.

```text
Python Application
        |
        v
OpenAI Client Object
        |
        v
Configured API Endpoint
        |
        v
LLM
```

## 4.2. Understanding the parameters

```python
base_url=os.getenv("BASE_URL")
```

Specifies the API endpoint where requests will be sent.

```python
api_key=os.getenv("API_KEY")
```

Supplies the configured API credential or placeholder required by the provider.

## 4.3. Why is the client created outside a function?

Your client is created at the module level.

```python
client = OpenAI(...)
```

Therefore, it is a global variable within `agent.py`.

Both of your regular functions can access it:

```python
def planner(user_request, tools):

    response = client.chat.completions.create(...)
```

```python
def generate_response(user_request, tool_result):

    response = client.chat.completions.create(...)
```

You do not need to create a new LLM client every time either function is called.

---

# 5. Importing MCP helper functions

```python
from mcp_client import (
    connect,
    disconnect,
    discover_tools,
    execute_tool
)
```

Here, you are importing functions from your own Python file rather than an external package.

Your project structure is:

```text
04_MCP/
│
├── server.py
├── mcp_client.py
├── test_client.py
├── agent.py
└── .env
```

The imported functions perform the following responsibilities.

| Function | Responsibility |
|---|---|
| `connect()` | Establishes a connection to the MCP server. |
| `disconnect()` | Closes the MCP connection. |
| `discover_tools()` | Retrieves available MCP tools. |
| `execute_tool()` | Executes a selected MCP tool. |

This demonstrates **modular programming and code reusability**.

Instead of writing MCP communication logic again inside `agent.py`, you reuse the functions already implemented inside `mcp_client.py`.

---

# 6. Understanding build_tool_descriptions()

This is the first function defined inside your `agent.py`.

## 6.1. Complete original code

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

## 6.2. Purpose of this function

When your MCP client discovers tools from the MCP server, it receives a list of tool objects.

Each tool object contains information such as:

- Tool name.
- Tool description.
- Tool input schema.
- Other supported metadata.

However, your planner is designed to provide tool information to the LLM through a text prompt.

Therefore, you need to convert the tool objects into a readable string.

That is exactly what `build_tool_descriptions()` does.

## 6.3. Understanding the function definition

```python
def build_tool_descriptions(tools):
```

| Component | Meaning |
|---|---|
| `def` | Defines a Python function. |
| `build_tool_descriptions` | Name of the function. |
| `tools` | Parameter that receives the discovered tools. |
| `:` | Indicates the beginning of the function body. |

Suppose the MCP server returns three tool objects.

For learning purposes, imagine their attributes contain the following information:

| Object | `name` | `description` |
|---|---|---|
| Tool 1 | `current_time` | Return the current date and time. |
| Tool 2 | `roll_dice` | Roll a six-sided dice. |
| Tool 3 | `generate_password` | Generate a secure password. |

The `tools` parameter receives the list containing these objects.

## 6.4. Understanding the empty string

```python
descriptions = ""
```

This creates an empty string and stores it inside the variable `descriptions`.

The purpose of this variable is to accumulate the descriptions of all available tools.

Consider a simple Python example:

```python
message = ""

message = message + "Hello "

message = message + "World"

print(message)
```

Output:

```text
Hello World
```

Initially, the variable contains nothing. After every operation, additional text is added to it.

The same programming logic is being used inside your function.

## 6.5. Understanding the for loop

```python
for tool in tools:
```

This loop iterates over each object inside the `tools` list.

During every iteration, the variable `tool` represents one MCP tool object.

| Iteration | Current value represented by `tool` |
|---|---|
| First | `current_time` tool object |
| Second | `roll_dice` tool object |
| Third | `generate_password` tool object |

A simpler example:

```python
tools = [
    "current_time",
    "roll_dice",
    "generate_password"
]

for tool in tools:

    print(tool)
```

Output:

```text
current_time
roll_dice
generate_password
```

In this simple example, the list contains strings. In your actual application, the list contains MCP tool objects.

## 6.6. Understanding object attributes

```python
tool.name
```

Accesses the name attribute of the current tool object.

```python
tool.description
```

Accesses the description attribute of the current tool object.

To understand this concept, consider the following basic Python class:

```python
class Tool:

    def __init__(self, name, description):

        self.name = name
        self.description = description
```

Create an object:

```python
tool = Tool(
    "roll_dice",
    "Roll a six-sided dice."
)
```

Access its attributes:

```python
print(tool.name)

print(tool.description)
```

Output:

```text
roll_dice
Roll a six-sided dice.
```

The actual MCP tool objects are created by the MCP library, but the attribute-access principle is the same.

## 6.7. Understanding the += operator

```python
descriptions += f"""
```

The `+=` operator adds the new string to the existing string.

For strings, the following two expressions produce the same result:

```python
descriptions += "Hello"
```

```python
descriptions = descriptions + "Hello"
```

### Additional Python example

```python
numbers = [10, 20, 30]

total = 0

for number in numbers:

    total += number

print(total)
```

Output:

```text
60
```

Here, we are accumulating numbers instead of strings.

| Iteration | Previous total | Current number | Updated total |
|---|---:|---:|---:|
| 1 | 0 | 10 | 10 |
| 2 | 10 | 20 | 30 |
| 3 | 30 | 30 | 60 |

Your `descriptions` variable follows the same accumulation pattern.

## 6.8. Understanding the multiline f-string

```python
descriptions += f"""
        Tool:
        {tool.name}

        Description:
        {tool.description}
        ----------------------------
    
        """
```

This code introduces two important Python concepts.

**Triple quotation marks:**

```python
"""
Multiple lines of text
can be written here.
"""
```

These allow a string to extend across multiple lines.

**The f-string prefix:**

```python
f"""
Tool:
{tool.name}
"""
```

The letter `f` allows Python expressions to be inserted inside curly brackets.

Consider:

```python
name = "roll_dice"

description = "Roll a six-sided dice."

message = f"""
Tool: {name}
Description: {description}
"""

print(message)
```

Output:

```text
Tool: roll_dice
Description: Roll a six-sided dice.
```

## 6.9. Complete loop execution simulation

**build_tool_descriptions() — Python loop simulator**

| Completed iterations | Current tool | Current value of descriptions |
|---:|---|---|
| 0 / 3 | None | `""` — Empty string |
| 1 / 3 | `current_time` | First tool description |
| 2 / 3 | `roll_dice` | First and second tool descriptions |
| 3 / 3 | `generate_password` | All three tool descriptions |

**Current value of descriptions — 1 / 3**

```text
Tool:
current_time

Description:
Return the current date and time.
----------------------------
```

**Current value of descriptions — 2 / 3**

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

**Current value of descriptions — 3 / 3**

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

Notice that after every iteration, the new tool description is added to the previous descriptions.

The variable is not reset because this statement:

```python
descriptions = ""
```

Is written outside the `for` loop.

If you initialized the empty string inside the loop, you would lose the descriptions from previous iterations.

## 6.10. Understanding the return statement

```python
return descriptions
```

After the loop completes, Python returns the accumulated string.

The indentation of this line is important.

### Correct approach

```python
def build_tool_descriptions(tools):

    descriptions = ""

    for tool in tools:

        descriptions += tool.name

    return descriptions
```

The function processes every tool before returning.

### Incorrect approach

```python
def build_tool_descriptions(tools):

    descriptions = ""

    for tool in tools:

        descriptions += tool.name

        return descriptions
```

Here, the `return` statement is inside the loop.

The function terminates after processing the first tool.

## 6.11. Final understanding of build_tool_descriptions()

```text
List of MCP Tool Objects
          |
          v
Initialize empty string
          |
          v
Loop through each tool
          |
          v
Extract tool.name
Extract tool.description
          |
          v
Append information to descriptions
          |
          v
Return complete descriptions string
          |
          v
Planner Prompt
```

This function is the bridge between MCP tool metadata and the text-based LLM planner.

---

# 7. Understanding planner()

The `planner()` function is the decision-making component of your AI agent.

It determines which MCP tool should be executed based on the user's request.

This is also the function where we made several important improvements during your debugging process.

## 7.1. Complete original code

```python
def planner(user_request, tools):

    # Get all available tool names
    available_tools = [tool.name for tool in tools]

    user_request = user_request.strip()

    # Directly return the tool name if it already exists
    if user_request in available_tools:
        return user_request

    # Build descriptions of all available tools
    tool_descriptions = build_tool_descriptions(tools)

    # Create the planner prompt
    prompt = f"""
Available Tools:

{tool_descriptions}

Valid Tool Names:

{available_tools}

User Request:

{user_request}

Select the most appropriate tool.

Return ONLY one exact tool name from the valid tool names.
Do not return descriptions or explanations.
If no tool matches, return NONE.
"""

    # Send the prompt to the LLM
    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=[
            {
                "role": "system",
                "content": "You are a tool selector. Return only an exact tool name or NONE."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0
    )

    # Extract the selected tool name
    tool_name = (
        response.choices[0].message.content or ""
    ).strip()

    # Validate the selected tool
    if tool_name not in available_tools:

        print("Invalid LLM output:", repr(tool_name))

        return None

    return tool_name
```

## 7.2. Understanding the function parameters

```python
def planner(user_request, tools):
```

This function accepts two parameters.

| Parameter | Purpose | Example |
|---|---|---|
| `user_request` | Contains the user's question or instruction. | `"Roll a dice for me"` |
| `tools` | Contains the list of discovered MCP tool objects. | Three available tool objects |

The purpose of this function is to return either a valid MCP tool name or `None`.

For example:

```python
"roll_dice"
```

Or:

```python
None
```

## 7.3. Understanding list comprehension

```python
available_tools = [tool.name for tool in tools]
```

This is one of the most important Python logic statements in your updated code.

It uses list comprehension to create a new list containing only the names of the available tools.

### General syntax of list comprehension

```python
new_list = [
    expression
    for item in iterable
]
```

In your case:

```python
available_tools = [
    tool.name
    for tool in tools
]
```

Breaking it down:

| Component | Responsibility |
|---|---|
| `tools` | Original list of MCP tool objects. |
| `for tool in tools` | Iterates through each tool object. |
| `tool.name` | Extracts the name of the current object. |
| `[]` | Creates a new list. |
| `available_tools` | Stores the newly created list. |

### Traditional for loop equivalent

The same logic can be written as:

```python
available_tools = []

for tool in tools:

    tool_name = tool.name

    available_tools.append(tool_name)
```

The list comprehension is simply a shorter way of expressing this logic.

### Mental diagram

```text
Original list: tools

name = "current_time"
description = "Return the current date and time."

name = "roll_dice"
description = "Roll a six-sided dice."

name = "generate_password"
description = "Generate a secure password."
          |
          v
[tool.name for tool in tools]
Extract only the name attribute
          |
          v
New list: available_tools
[
    "current_time",
    "roll_dice",
    "generate_password"
]
```

### Execution table

| Iteration | Expression | New list |
|---|---|---|
| 1 | `tool.name` → `"current_time"` | `["current_time"]` |
| 2 | `tool.name` → `"roll_dice"` | `["current_time", "roll_dice"]` |
| 3 | `tool.name` → `"generate_password"` | `["current_time", "roll_dice", "generate_password"]` |

The final value becomes:

```python
available_tools = [
    "current_time",
    "roll_dice",
    "generate_password"
]
```

### Additional Python practice examples

**Example 1 — Extract employee names**

```python
employees = [
    {"name": "Ali", "salary": 50000},
    {"name": "Ahmed", "salary": 60000},
    {"name": "Usman", "salary": 70000}
]

names = [
    employee["name"]
    for employee in employees
]

print(names)
```

Output:

```python
["Ali", "Ahmed", "Usman"]
```

**Example 2 — Calculate squares**

```python
numbers = [1, 2, 3, 4, 5]

squares = [
    number ** 2
    for number in numbers
]

print(squares)
```

Output:

```python
[1, 4, 9, 16, 25]
```

**Example 3 — Extract even numbers**

```python
numbers = [1, 2, 3, 4, 5, 6]

even_numbers = [
    number
    for number in numbers
    if number % 2 == 0
]

print(even_numbers)
```

Output:

```python
[2, 4, 6]
```

Your planner uses the simpler form of list comprehension without a filtering condition.

## 7.4. Understanding strip()

```python
user_request = user_request.strip()
```

The `strip()` method removes whitespace from the beginning and end of a string.

Consider:

```python
user_request = "   roll_dice   "

print(user_request)
```

The variable contains unnecessary spaces.

After executing:

```python
user_request = user_request.strip()
```

The value becomes:

```python
"roll_dice"
```

This is important because the following two strings are not equal:

```python
"roll_dice"
```

```python
" roll_dice "
```

### Different scenarios

| Original input | After `.strip()` |
|---|---|
| `"roll_dice"` | `"roll_dice"` |
| `"  roll_dice"` | `"roll_dice"` |
| `"roll_dice  "` | `"roll_dice"` |
| `"  current_time  "` | `"current_time"` |
| `"\nroll_dice\n"` | `"roll_dice"` |
| `"roll dice"` | `"roll dice"` |

Notice that `.strip()` does not remove spaces between words or convert uppercase letters into lowercase.

## 7.5. Understanding direct tool selection

```python
if user_request in available_tools:

    return user_request
```

This condition was added to resolve one of your original errors.

Previously, when you entered:

```text
current_time
```

Your application sent this request to the LLM, even though you had already provided the exact name of an existing MCP tool.

The LLM sometimes returned:

```text
tool: roll_dice
description: Roll a six-sided dice.
```

The updated condition avoids this unnecessary LLM call.

### Understanding the in operator

The `in` operator checks whether a value exists inside a collection.

Example:

```python
fruits = [
    "apple",
    "banana",
    "mango"
]

print("mango" in fruits)
```

Output:

```python
True
```

Another example:

```python
print("orange" in fruits)
```

Output:

```python
False
```

Your planner uses exactly the same membership-checking logic.

### Scenario 1 — Exact tool name

```python
user_request = "roll_dice"

available_tools = [
    "current_time",
    "roll_dice",
    "generate_password"
]
```

Python evaluates:

```python
if "roll_dice" in available_tools:
```

The condition is `True`.

Therefore:

```python
return user_request
```

Returns:

```python
"roll_dice"
```

### Scenario 2 — Natural-language request

```python
user_request = "Roll a dice for me"
```

Python evaluates:

```python
if "Roll a dice for me" in available_tools:
```

The condition is `False`.

Therefore, Python skips the `return` statement and continues executing the remaining planner logic.

### Interactive condition simulator

**Available tools:** `current_time`, `roll_dice`, `generate_password`

**Enter a user request:** `"  roll_dice  "`

**After user_request.strip():** `"roll_dice"`

**Condition being evaluated:**

```python
if "roll_dice" in available_tools:
```

**Condition result:** True

**Return immediately**

Returned value: `"roll_dice"`

| User request | After user_request.strip() | Condition result | Action |
|---|---|---|---|
| `"  roll_dice  "` | `"roll_dice"` | True | Return immediately |
| `current_time` | `current_time` | True | Return immediately |
| `roll_dice` | `roll_dice` | True | Return immediately |
| `Roll a dice for me` | `Roll a dice for me` | False | Continue to LLM planner |
| `Generate a password` | `Generate a password` | False | Continue to LLM planner |
| `Hello` | `Hello` | False | Continue to LLM planner |

The input is not an exact registered tool name. (For the False scenarios.)

### Understanding early return

Whenever Python executes a `return` statement, the current function terminates.

Therefore:

```python
if user_request in available_tools:

    return user_request
```

Means that the remaining code inside `planner()` will not execute when the condition becomes `True`.

This programming technique is called an **early return**.

### Benefits of this approach

| Benefit | Explanation |
|---|---|
| Reduced latency | Avoids waiting for the LLM planner. |
| Reduced API usage | Removes unnecessary model requests. |
| Deterministic selection | Returns the exact registered tool name. |
| Improved reliability | Prevents the model from selecting a different tool for an exact-name request. |

An important distinction is that you still use the LLM for final response generation, except when generating passwords.

## 7.6. Calling build_tool_descriptions()

```python
tool_descriptions = build_tool_descriptions(tools)
```

This line calls the function we studied in Section 6.

The list of MCP tool objects is passed as an argument.

The returned descriptions string is stored in:

```python
tool_descriptions
```

Notice the difference between these three variables.

| Variable | Data type | Content |
|---|---|---|
| `tools` | List of MCP tool objects | Names, descriptions, schemas and metadata. |
| `available_tools` | List of strings | Only tool names. |
| `tool_descriptions` | String | Formatted names and descriptions. |

Do not confuse these variables.

Each serves a different purpose.

## 7.7. Understanding the dynamic planner prompt

```python
prompt = f"""
Available Tools:

{tool_descriptions}

Valid Tool Names:

{available_tools}

User Request:

{user_request}

Select the most appropriate tool.

Return ONLY one exact tool name from the valid tool names.
Do not return descriptions or explanations.
If no tool matches, return NONE.
"""
```

This is a dynamically constructed prompt.

The prompt contains three variables:

```python
{tool_descriptions}
```

```python
{available_tools}
```

```python
{user_request}
```

Python replaces these expressions with their actual values when constructing the string.

Suppose the user enters:

```text
What is the current time?
```

The LLM receives a prompt resembling the following, with indentation simplified for readability.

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

Valid Tool Names:

['current_time', 'roll_dice', 'generate_password']

User Request:

What is the current time?

Select the most appropriate tool.

Return ONLY one exact tool name from the valid tool names.
Do not return descriptions or explanations.
If no tool matches, return NONE.
```

The expected LLM output is:

```text
current_time
```

### Why are we providing both tool descriptions and valid tool names?

Tool descriptions help the LLM understand the purpose of each tool.

Valid tool names help the LLM understand the permitted output values.

| Prompt information | Purpose |
|---|---|
| Tool names | Identify available actions. |
| Tool descriptions | Explain when each action should be used. |
| Valid tool names | Restrict the expected response format. |
| User request | Identify the user's intention. |
| Instructions | Guide the LLM's behaviour. |

Providing these instructions improves the probability of a correct response, but the LLM is not technically forced to follow them. That is why Python validation is still necessary.

## 7.8. Understanding client.chat.completions.create()

```python
response = client.chat.completions.create(
    model=os.getenv("MODEL"),
    messages=[
        {
            "role": "system",
            "content": "You are a tool selector. Return only an exact tool name or NONE."
        },
        {
            "role": "user",
            "content": prompt
        }
    ],
    temperature=0
)
```

This is the actual LLM API call.

Until this line, your application has only been performing ordinary Python operations such as list comprehension, conditions, string manipulation and function calls.

At this line, your application sends a request to the configured LLM API.

### Understanding the object structure

```text
client
  |
  └── chat
       |
       └── completions
            |
            └── create()
```

| Component | Meaning |
|---|---|
| `client` | OpenAI SDK client object. |
| `chat` | Interface for chat-related operations. |
| `completions` | Interface for chat completion operations. |
| `create()` | Method that sends the completion request. |
| `response` | Variable storing the returned API response object. |

### Understanding the model parameter

```python
model=os.getenv("MODEL"),
```

Retrieves the model name from your environment variables.

For example, if your `.env` file contains:

```env
MODEL=llama3.2:3b
```

Then Python effectively passes:

```python
model="llama3.2:3b"
```

This is an example model name; your actual configured model may be different.

## 7.9. Understanding messages, lists and dictionaries

```python
messages=[
    {
        "role": "system",
        "content": "You are a tool selector. Return only an exact tool name or NONE."
    },
    {
        "role": "user",
        "content": prompt
    }
]
```

This code contains a list with two dictionaries.

```text
messages — List
│
├── Dictionary 1
│   ├── role: system
│   └── content: Planner instructions
│
└── Dictionary 2
    ├── role: user
    └── content: Dynamic planner prompt
```

### Understanding Python dictionaries

A dictionary stores information using key-value pairs.

Example:

```python
student = {
    "name": "Ali",
    "age": 25
}
```

Here:

```python
"name"
```

Is a key.

```python
"Ali"
```

Is its corresponding value.

Your LLM messages use the same dictionary structure.

### Understanding the system message

```python
{
    "role": "system",
    "content": "You are a tool selector. Return only an exact tool name or NONE."
}
```

The system message defines the expected behaviour of the LLM.

Here, you are instructing the model to act as a tool selector rather than a general conversational assistant.

### Understanding the user message

```python
{
    "role": "user",
    "content": prompt
}
```

The user message contains the dynamically constructed prompt.

It provides the available tools, descriptions, valid names and actual user request.

```text
System message — Behaviour
You are a tool selector.
Return only an exact tool name or NONE.

User message — Task and context
Available tools: current_time, roll_dice, generate_password
What is the current time?
          |
          v
         LLM
          |
          v
Expected output
current_time
```

## 7.10. Understanding temperature

```python
temperature=0
```

Temperature controls the amount of randomness in the model's token-selection process.

Generally, a lower temperature encourages more predictable responses, while a higher temperature allows greater variation.

For a tool selection task, you do not need creativity.

You need the model to select an exact tool name.

| Temperature | General behaviour | Typical use case |
|---:|---|---|
| 0 | Lowest randomness | Tool selection, classification |
| 0.3 | Relatively low randomness | Factual responses |
| 0.7 | Greater variation | Conversational writing |
| 1.0 | More varied generation | Creative tasks |

These are general guidelines, not guaranteed behaviours across every model.

Even with `temperature=0`, an LLM can select an incorrect tool or fail to follow instructions. It does not guarantee identical or correct responses in every situation.

## 7.11. Understanding the LLM response object

```python
tool_name = (
    response.choices[0].message.content or ""
).strip()
```

This statement contains several important Python concepts:

- Object attribute access.
- List indexing.
- The `or` operator.
- String manipulation.
- Assignment.

Let us understand each part independently.

### Step 1 — response

```python
response
```

Contains the complete API response object returned by the LLM provider.

### Step 2 — response.choices

```python
response.choices
```

Accesses the list of generated choices.

### Step 3 — response.choices[0]

```python
response.choices[0]
```

Retrieves the first generated choice.

Remember that Python indexing starts from zero.

### Step 4 — response.choices[0].message

```python
response.choices[0].message
```

Accesses the message object associated with the first generated choice.

### Step 5 — response.choices[0].message.content

```python
response.choices[0].message.content
```

Retrieves the text generated by the LLM.

```text
response
Complete API response object
        |
        v
response.choices
List of generated choices
        |
        v
response.choices[0]
First choice
        |
        v
response.choices[0].message
Message object
        |
        v
response.choices[0].message.content
Generated text: "roll_dice"
```

A simplified dictionary representation of the response might look like:

```python
{
    "choices": [
        {
            "message": {
                "content": "roll_dice"
            }
        }
    ]
}
```

This dictionary is only a conceptual representation. Your actual OpenAI SDK response is an object, which is why you use dot notation.

## 7.12. Understanding the or operator

```python
response.choices[0].message.content or ""
```

This is another important improvement that we introduced while debugging your original code.

Suppose the LLM returns:

```python
"roll_dice"
```

Then:

```python
"roll_dice" or ""
```

Returns:

```python
"roll_dice"
```

But suppose the LLM returns:

```python
None
```

Then:

```python
None or ""
```

Returns:

```python
""
```

### Why is this necessary?

If you directly execute:

```python
tool_name = response.choices[0].message.content

return tool_name.strip()
```

And `tool_name` contains `None`, Python attempts:

```python
None.strip()
```

This produces:

```text
AttributeError: 'NoneType' object has no attribute 'strip'
```

The updated code prevents that particular error by replacing a falsy content value with an empty string.

### Understanding truthy and falsy values

| First value | Expression | Result |
|---|---|---|
| `"roll_dice"` | `"roll_dice" or ""` | `"roll_dice"` |
| `"current_time"` | `"current_time" or ""` | `"current_time"` |
| `None` | `None or ""` | `""` |
| `""` | `"" or ""` | `""` |
| `"NONE"` | `"NONE" or ""` | `"NONE"` |

Notice that Python's `None` and the string `"NONE"` are completely different.

```python
None
```

Represents the absence of a value.

```python
"NONE"
```

Is an ordinary string containing four characters.

### Beginner-friendly equivalent code

Instead of writing:

```python
tool_name = (
    response.choices[0].message.content or ""
).strip()
```

You could write:

```python
tool_name = response.choices[0].message.content

if not tool_name:

    tool_name = ""

tool_name = tool_name.strip()
```

Both implement the same logic for the expected string or `None` content.

The original version is simply more concise.

## 7.13. Complete response extraction scenarios

| Raw LLM output | After `or ""` | After `.strip()` |
|---|---|---|
| `"roll_dice"` | `"roll_dice"` | `"roll_dice"` |
| `"  roll_dice  "` | `"  roll_dice  "` | `"roll_dice"` |
| `"\ncurrent_time\n"` | `"\ncurrent_time\n"` | `"current_time"` |
| `None` | `""` | `""` |
| `"NONE"` | `"NONE"` | `"NONE"` |
| `"tool: roll_dice"` | `"tool: roll_dice"` | `"tool: roll_dice"` |

The final example demonstrates why `.strip()` alone cannot solve the original error.

It removes unnecessary surrounding whitespace, not additional words or descriptions.

## 7.14. Understanding tool-name validation

```python
if tool_name not in available_tools:

    print("Invalid LLM output:", repr(tool_name))

    return None
```

This is the most important reliability improvement in your planner.

Previously, your application trusted the LLM response and passed it directly to the MCP server.

That produced the following error:

```text
fastmcp.exceptions.ToolError: Unknown tool
```

The updated condition verifies that the LLM output exactly matches one of the registered tool names.

### Understanding the not in operator

The `not in` operator checks whether a value does not exist inside a collection.

Example:

```python
available_tools = [
    "current_time",
    "roll_dice",
    "generate_password"
]

tool_name = "get_time"

print(tool_name not in available_tools)
```

Output:

```python
True
```

Because `"get_time"` does not exist in the list.

### Different validation scenarios

| LLM output | `not in` condition | Action |
|---|---|---|
| `"current_time"` | False | Return valid tool name |
| `"roll_dice"` | False | Return valid tool name |
| `"generate_password"` | False | Return valid tool name |
| `"get_current_time"` | True | Return `None` |
| `"tool: roll_dice"` | True | Return `None` |
| `"roll_dice()"` | True | Return `None` |
| `"NONE"` | True | Return `None` |
| `""` | True | Return `None` |

### Interactive validation simulator

**LLM output validation**

**Simulated LLM response:**

```text
tool: roll_dice
Description: Roll a six-sided dice.
```

**After .strip():**

```python
"tool: roll_dice\nDescription: Roll a six-sided dice."
```

```python
if tool_name not in available_tools:
```

**Condition result:** True

**Return value:** None

Invalid tool name — execution prevented

| Simulated LLM response | After .strip() | Condition result | Return value | Validation |
|---|---|---|---|---|
| `roll_dice` | `"roll_dice"` | False | `"roll_dice"` | Valid tool name — execution permitted |
| `"  current_time  "` | `"current_time"` | False | `"current_time"` | Valid tool name — execution permitted |
| `tool: roll_dice` | `"tool: roll_dice"` | True | None | Invalid tool name — execution prevented |
| `roll_dice()` | `"roll_dice()"` | True | None | Invalid tool name — execution prevented |
| `NONE` | `"NONE"` | True | None | Invalid tool name — execution prevented |
| Empty string | `""` | True | None | Invalid tool name — execution prevented |

## 7.15. Understanding repr()

```python
print("Invalid LLM output:", repr(tool_name))
```

The `repr()` function returns a printable representation of a Python object.

It is especially useful during debugging because it makes hidden whitespace and escape characters easier to identify.

Consider:

```python
tool_name = "\nroll_dice\n"

print(tool_name)
```

Output:

```text

roll_dice

```

Now execute:

```python
print(repr(tool_name))
```

Output:

```text
'\nroll_dice\n'
```

This makes the newline characters visible.

### Difference between print() and repr()

```python
value = "  Hello  "

print(value)

print(repr(value))
```

Output:

```text
  Hello  
'  Hello  '
```

The quotes in the `repr()` output help you identify the surrounding spaces.

In your planner, `repr()` helps you investigate unexpected model-generated text. Since you have already applied `.strip()`, leading and trailing whitespace will have been removed, but internal newline characters and additional text can still be inspected.

## 7.16. Understanding return None

```python
return None
```

When the selected tool name is invalid, the planner terminates and returns `None`.

For example:

```python
tool_name = planner(
    user_request,
    tools
)
```

If the planner produces an invalid output, the value stored inside `tool_name` becomes:

```python
None
```

Your `main()` function then checks this value before executing the tool.

This is how the planner and main function cooperate to prevent errors.

## 7.17. Understanding the final return statement

```python
return tool_name
```

If the selected tool name passes validation, the condition:

```python
if tool_name not in available_tools:
```

Becomes `False`.

Python skips the invalid-output block and executes:

```python
return tool_name
```

The calling function receives the valid tool name.

## 7.18. Complete planner execution flow

```text
planner(user_request, tools)
          |
          v
Extract available tool names
          |
          v
Clean user input using .strip()
          |
          v
Does the input match an exact tool name?
          |
    +-----+------------------+
    | Yes                    | No
    v                        v
return user_request      Build tool descriptions
Skip LLM call                |
                             v
                         Construct prompt
                             |
                             v
                         Call LLM
                             |
                             v
                         Extract and validate output
                             |
                   +---------+---------+
                   | Valid             | Invalid
                   v                   v
             return tool_name      return None
```

## 7.19. Important Agentic AI concept — deterministic and probabilistic logic

Your planner now combines two different approaches.

| Approach | Deterministic Python logic | Probabilistic LLM logic |
|---|---|---|
| Implementation | `if user_request in available_tools` | `client.chat.completions.create()` |
| Decision source | Exact membership condition | Model-generated response |
| Output predictability | Predictable for a given input | May vary or be incorrect |
| Example | `roll_dice` | `"Could you roll a dice for me?"` |
| Validation required | Basic input checking | Model output checking |

This combination is a useful design pattern in AI applications.

Use ordinary Python logic when a decision can be made reliably without an LLM. Use the LLM when interpreting natural language is necessary.

However, your validation currently checks only whether the selected tool exists. It cannot detect every case where the LLM selects an existing but inappropriate tool.

---

# 8. Understanding generate_response()

This is the second LLM-based component of your AI agent.

Its responsibility is completely different from the planner.

The planner decides what action should be performed.

The response generator communicates the result of that action to the user.

## 8.1. Complete original code

```python
def generate_response(user_request, tool_result):

    # Create a prompt using the user request and tool result
    prompt = f"""
The user asked:

{user_request}

The tool returned:

{tool_result}

Respond directly to the user in a natural, conversational way.

Use the tool result as the factual source.
Transform raw tool output into a human-friendly answer.
Do not simply copy raw values when a natural sentence would be better.
Do not add information that is not needed to answer the request.
Do not mention tools, internal processing, planning, or reasoning.
Keep the response concise.
"""

    # Send the prompt to the LLM
    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    # Extract and return the generated response
    return response.choices[0].message.content
```

## 8.2. Understanding the function parameters

```python
def generate_response(user_request, tool_result):
```

This function accepts two arguments.

| Parameter | Responsibility | Example |
|---|---|---|
| `user_request` | Original question entered by the user. | `"roll_dice"` |
| `tool_result` | Actual result generated by the MCP tool. | `"4"` |

Notice that this function does not receive the complete list of available tools.

It does not need to select a tool because that responsibility has already been completed by the planner.

## 8.3. Why do we pass both arguments?

Suppose the tool returns:

```python
tool_result = "4"
```

If you send only this number to the LLM, the model may not understand its meaning.

The number could represent a dice result, a calculation, a document count or some other information.

Therefore, you also provide the original request.

```python
user_request = "Roll a dice for me"
```

Now the model receives both the context and the factual result.

```text
User request: Roll a dice for me

Tool result: 4
```

The expected response is:

```text
You rolled a 4!
```

## 8.4. Understanding the response prompt

```python
prompt = f"""
The user asked:

{user_request}

The tool returned:

{tool_result}
...
"""
```

This creates a multiline f-string containing the user request and tool output.

For example, suppose:

```python
user_request = "current_time"

tool_result = "11-12-2026 20:47:22"
```

The actual prompt becomes:

```text
The user asked:

current_time

The tool returned:

11-12-2026 20:47:22

Respond directly to the user in a natural, conversational way.

Use the tool result as the factual source.
Transform raw tool output into a human-friendly answer.
Do not simply copy raw values when a natural sentence would be better.
Do not add information that is not needed to answer the request.
Do not mention tools, internal processing, planning, or reasoning.
Keep the response concise.
```

This is the same date and time that appeared in your earlier debugging output.

An appropriate response would be:

```text
The current date and time is December 11, 2026,
at 8:47:22 PM.
```

## 8.5. Understanding every prompt instruction

| Instruction | Purpose |
|---|---|
| Respond directly to the user | Generate a user-facing answer. |
| Use the tool result as the factual source | Base the answer on the actual tool output. |
| Transform raw tool output | Convert technical data into readable language. |
| Do not simply copy raw values | Encourage a natural sentence. |
| Do not add unnecessary information | Reduce irrelevant content. |
| Do not mention internal processing | Hide unnecessary implementation details from the user-facing answer. |
| Keep the response concise | Avoid unnecessarily lengthy responses. |

The most important instruction is:

```text
Use the tool result as the factual source.
```

This introduces the concept of **factual grounding**.

## 8.6. Understanding factual grounding

Factual grounding means providing relevant factual information to an LLM so that it can generate an answer based on that information rather than relying entirely on its internal knowledge.

Consider the current-time tool.

Without MCP:

```text
User asks for current time
          |
          v
LLM
          |
          v
May not know the actual current time
```

With MCP:

```text
User asks for current time
          |
          v
MCP tool retrieves actual system time
          |
          v
Actual time passed to LLM
          |
          v
LLM generates grounded response
```

```text
Original user request         Actual MCP result
current_time                  11-12-2026 20:47:22
           |                         |
           +-----------+-------------+
                       |
                       v
              generate_response()
Combine the user request with external factual information
                       |
                       v
                      LLM
                       |
                       v
Expected grounded response
The current time is 8:47:22 PM on December 11, 2026.
```

Providing factual context does not guarantee that the LLM will use it correctly. Your earlier response, `"Okay, I'm ready. Let's get started."`, demonstrated this limitation.

## 8.7. Relationship between factual grounding and RAG

Since you are also studying RAG, this is an important connection to understand.

| Component | Traditional RAG | Your MCP agent |
|---|---|---|
| External information source | Documents and databases | MCP tools |
| Information acquisition | Retrieval | Tool execution |
| Context | Retrieved document passages | Actual tool result |
| Prompt construction | Question + retrieved context | Question + tool result |
| Final step | LLM generates answer | LLM generates answer |

Both architectures provide external context to the LLM.

However, your current project is a tool-using AI agent, not a document-based RAG system.

In the future, you could expose a RAG retrieval function as an MCP tool and combine both architectures.

## 8.8. Understanding the second LLM call

```python
response = client.chat.completions.create(
    model=os.getenv("MODEL"),
    messages=[
        {
            "role": "user",
            "content": prompt
        }
    ]
)
```

You are using the same global OpenAI client that was used inside `planner()`.

However, the prompt and expected output are different.

| Planner | Response generator |
|---|---|
| Receives user request and available tools. | Receives user request and tool result. |
| Selects a tool. | Communicates the result. |
| Expected to return an exact tool name. | Expected to return natural language. |
| Explicitly uses `temperature=0`. | Does not explicitly configure temperature. |
| Uses system and user messages. | Uses a user message only. |
| Validates the returned tool name. | Does not validate the generated answer. |

The final three differences are particularly important when comparing your functions.

In your latest pasted code, the `generate_response()` function does not include the response validation or fallback logic we previously discussed.

I am explaining the exact version you provided, not silently adding those improvements.

## 8.9. Understanding the return statement

```python
return response.choices[0].message.content
```

This retrieves the generated text from the API response object and returns it to `main()`.

For example:

```python
final_answer = generate_response(
    "roll_dice",
    "4"
)
```

Expected value:

```python
final_answer = "You rolled a 4!"
```

The function does not print the answer itself.

It returns the answer, allowing the calling function to decide what to do with it.

This is a useful separation of responsibilities.

---

# 9. Understanding main()

The `main()` function is the central coordinator of your AI agent.

Every important operation in your application is executed from this function.

## 9.1. Complete original code

```python
async def main():

    # Step 1: Connect to the MCP Server.
    client = await connect()

    try:

        # Step 2: Discover all available tools.
        tools = await discover_tools(client)

        print()
        print("Available Tools")
        print("----------------")

        for tool in tools:
            print(tool.name)

        print()

        # Step 3: Take the user input.
        user_request = input("User : ")

        # Step 4: Select the appropriate tool.
        tool_name = planner(
            user_request,
            tools
        )

        # Validate the planner output.
        if tool_name is None:

            print("No valid tool was selected.")

            return

        print()

        print(
            "Planner Selected:",
            tool_name
        )

        # Step 5: Execute the selected tool.
        tool_result = await execute_tool(
            client,
            tool_name
        )

        # Extract the actual tool result.
        tool_text = tool_result.content[0].text

        print("Raw Tool Result:", tool_result)

        print("Extracted Tool Result:", tool_text)

        print("Data Type:", type(tool_text))

        # Display passwords directly without sending them to the LLM.
        if tool_name == "generate_password":

            print("Generated Password:", tool_text)

            return

        # Step 6: Generate a natural language response.
        final_answer = generate_response(
            user_request,
            tool_text
        )

        print()

        print(final_answer)

    finally:

        # Step 7: Disconnect from the MCP Server.
        await disconnect(client)
```

## 9.2. Understanding async def main()

```python
async def main():
```

This defines an asynchronous Python function named `main`.

You use `async` because this function contains asynchronous operations such as:

```python
await connect()
```

```python
await discover_tools(client)
```

```python
await execute_tool(client, tool_name)
```

```python
await disconnect(client)
```

### Difference between normal and asynchronous functions

| Normal function | Asynchronous function |
|---|---|
| Defined using `def` | Defined using `async def` |
| Calling it executes its body | Calling it creates a coroutine |
| Normally called directly | Usually awaited or scheduled |
| Can perform blocking operations | Can suspend execution at appropriate await points |

### Simple synchronous example

```python
def add_numbers(a, b):

    return a + b

result = add_numbers(10, 20)

print(result)
```

Output:

```text
30
```

### Simple asynchronous example

```python
import asyncio

async def add_numbers(a, b):

    return a + b

async def main():

    result = await add_numbers(10, 20)

    print(result)

asyncio.run(main())
```

Output:

```text
30
```

The addition itself does not require asynchronous programming. This example is only intended to demonstrate the syntax.

Asynchronous programming becomes useful when your application needs to wait for I/O operations, such as network requests or communication with an MCP server.

Since you also practice Python inside Jupyter notebooks, you can generally use:

```python
await main()
```

When the notebook already has a running event loop.

---

## 9.3. Step 1 — Connect to the MCP server

```python
client = await connect()
```

This calls the asynchronous `connect()` function imported from `mcp_client.py`.

Internally, your helper function creates a FastMCP client and establishes the connection.

```text
agent.py
    |
    v
connect()
    |
    v
mcp_client.py
    |
    v
Create FastMCP Client
    |
    v
Connect to MCP Server
    |
    v
Return connected client object
    |
    v
Store object in client variable
```

The `await` keyword waits for the connection operation to complete before proceeding to the next statement in `main()`.

After a successful connection, your terminal displays:

```text
Connected to MCP Server.
```

This message is generated by the `connect()` function, not directly by `main()`.

## 9.4. Understanding the two client objects

This is a particularly important Python concept in your project.

At the beginning of `agent.py`, you wrote:

```python
client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)
```

But inside `main()`, you also wrote:

```python
client = await connect()
```

You are using the same variable name for two different objects.

Why does this not produce an error?

Because of **variable scope**.

### Global and local variable scope

```text
Global scope — agent.py
│
├── client = OpenAI(...)
│   LLM client
│
├── planner()
│   Uses global client
│
├── generate_response()
│   Uses global client
│
└── Local scope — main()
    │
    └── client = await connect()
        MCP client
        Used by discover_tools(), execute_tool() and disconnect().
```

### Understanding variable scope through a simple example

```python
number = 100

def first_function():

    print(number)


def second_function():

    number = 200

    print(number)


first_function()

second_function()

print(number)
```

Output:

```text
100
200
100
```

The local variable inside `second_function()` does not overwrite the global variable.

The same principle applies to your two client objects.

| Variable | Scope | Actual object |
|---|---|---|
| `client = OpenAI(...)` | Global | LLM client |
| `client = await connect()` | Local to `main()` | MCP client |

Although your current implementation is valid Python, more descriptive variable names such as `llm_client` and `mcp_client` would make future projects easier to understand.

---

## 9.5. Understanding the try block

```python
try:
```

This introduces exception-handling and resource-cleanup logic.

Your application opens an MCP connection before entering the `try` block.

After the connection is established, several operations can potentially fail.

For example, the model API may become unavailable, tool execution may fail, or the LLM may return unexpected information.

You experienced these issues during debugging.

The purpose of combining `try` with `finally` is to ensure that your application attempts to close the MCP connection even if an error occurs during the remaining operations.

### Simple Python example

```python
try:

    number = 10 / 0

finally:

    print("Cleanup operation executed.")
```

Output includes:

```text
Cleanup operation executed.

ZeroDivisionError: division by zero
```

The `finally` block executes even though the division operation fails.

An important distinction is that `finally` performs cleanup. It does not automatically catch or suppress exceptions.

Your current `main()` function does not contain an `except` block.

---

## 9.6. Step 2 — Discover all available tools

```python
tools = await discover_tools(client)
```

The connected MCP client is passed to the `discover_tools()` function.

Inside `mcp_client.py`, that helper executes:

```python
tools = await client.list_tools()

return tools
```

The MCP server returns its registered tool objects.

Your `tools` variable receives those objects.

Conceptually:

```python
tools = [
    current_time_tool_object,
    roll_dice_tool_object,
    generate_password_tool_object
]
```

These names are illustrative placeholders for the actual MCP tool objects.

This is called **dynamic tool discovery**.

Your AI agent does not maintain a permanently hardcoded list of tool names. It retrieves the tools from the server during execution.

If you register another tool on the server, it can be included in the next discovery operation.

However, discovering a new tool does not automatically mean your current planner can provide any required arguments to that tool.

## 9.7. Printing the available tools

```python
print()
print("Available Tools")
print("----------------")
```

These statements format the terminal output.

The empty `print()` produces a blank line.

The next statement prints the heading, and the third prints a separator.

```python
for tool in tools:
    print(tool.name)
```

This loop iterates through the discovered tool objects and prints their names.

| Iteration | `tool.name` |
|---:|---|
| 1 | `current_time` |
| 2 | `roll_dice` |
| 3 | `generate_password` |

Complete output:

```text

Available Tools
----------------
current_time
roll_dice
generate_password

```

Notice that these print statements are intended for the terminal user or developer.

They do not send this information to the LLM.

The tool descriptions are sent to the LLM separately through the `planner()` function.

---

## 9.8. Step 3 — Receive user input

```python
user_request = input("User : ")
```

`input()` is a built-in Python function used to receive text from the user.

When Python reaches this statement, it waits for the user to enter information.

Terminal output:

```text
User :
```

Suppose you enter:

```text
roll_dice
```

After pressing Enter, the variable contains:

```python
user_request = "roll_dice"
```

### Understanding the return type of input()

The `input()` function returns a string.

For example:

```python
number = input("Enter a number: ")

print(type(number))
```

If the user enters `100`, the output is still:

```text
<class 'str'>
```

To convert it into an integer, you would need:

```python
number = int(number)
```

In your AI agent, you want the user's request as a string because it will be used for tool-name matching and prompt construction.

---

## 9.9. Step 4 — Call the planner

```python
tool_name = planner(
    user_request,
    tools
)
```

This calls your `planner()` function.

You pass two arguments:

```python
user_request
```

The original user input.

```python
tools
```

The list of MCP tool objects discovered earlier.

Suppose:

```python
user_request = "roll_dice"
```

The planner receives the request and executes:

```python
available_tools = [tool.name for tool in tools]
```

Then:

```python
if user_request in available_tools:

    return user_request
```

Since `"roll_dice"` is an exact registered tool name, the planner returns it immediately.

The value stored in `main()` becomes:

```python
tool_name = "roll_dice"
```

If you instead enter:

```text
Please roll a dice for me.
```

The planner proceeds to the LLM-based selection process.

## 9.10. Why are we not using await with planner()?

You wrote:

```python
tool_name = planner(
    user_request,
    tools
)
```

Instead of:

```python
tool_name = await planner(
    user_request,
    tools
)
```

This is because the planner was defined using:

```python
def planner(user_request, tools):
```

It is a normal synchronous function.

The OpenAI client you created is also the synchronous client.

Your program can call normal functions from inside an asynchronous function.

| Function | Type | Requires `await` in your code? |
|---|---|---|
| `connect()` | Asynchronous | Yes |
| `discover_tools()` | Asynchronous | Yes |
| `build_tool_descriptions()` | Synchronous | No |
| `planner()` | Synchronous | No |
| `execute_tool()` | Asynchronous | Yes |
| `generate_response()` | Synchronous | No |
| `disconnect()` | Asynchronous | Yes |

One limitation is that the synchronous LLM calls and terminal `input()` can block the event loop while they execute.

For your current single-request learning project, this is manageable. More concurrent applications may benefit from an asynchronous LLM client and nonblocking input handling.

---

## 9.11. Validating the planner output

```python
if tool_name is None:

    print("No valid tool was selected.")

    return
```

This condition was added because your planner can return either a valid tool name or `None`.

### Understanding the is operator

Python provides the `is` operator to check object identity.

For checking whether a variable contains `None`, the recommended pattern is:

```python
if variable is None:
```

Consider:

```python
result = None

if result is None:

    print("No result available.")
```

Output:

```text
No result available.
```

### Scenario 1 — Valid tool selected

```python
tool_name = "roll_dice"
```

Python checks:

```python
if tool_name is None:
```

The condition is `False`.

The application continues to tool execution.

### Scenario 2 — Invalid tool selected

```python
tool_name = None
```

The condition is `True`.

Python executes:

```python
print("No valid tool was selected.")

return
```

The application exits `main()` after running the `finally` block.

### Interactive validation demonstration

**Value returned by planner()**

```python
if tool_name is None:
```

| Value returned by planner() | Condition result | Operation | Action |
|---|---|---|---|
| `"roll_dice"` | False | Continue to `execute_tool(client, "roll_dice")` | Continue tool execution |
| `"current_time"` | False | Continue to `execute_tool(client, "current_time")` | Continue tool execution |
| `"generate_password"` | False | Continue to `execute_tool(client, "generate_password")` | Continue tool execution |
| `None` | True | `print("No valid tool was selected.")` then `return` | Disconnect and exit |

### Why do we need validation in both functions?

Inside the planner:

```python
if tool_name not in available_tools:

    return None
```

Inside main:

```python
if tool_name is None:

    return
```

These two conditions serve different purposes.

| Location | Responsibility |
|---|---|
| `planner()` | Determines whether the LLM output is a valid tool name. |
| `main()` | Determines whether execution should continue. |

Without the second condition, `main()` might attempt:

```python
await execute_tool(
    client,
    None
)
```

Which is not a valid tool call.

This demonstrates how return values and conditions are used to control communication between functions.

## 9.12. Printing the planner decision

```python
print()

print(
    "Planner Selected:",
    tool_name
)
```

Suppose:

```python
tool_name = "roll_dice"
```

The output becomes:

```text
Planner Selected: roll_dice
```

The `print()` statement accepts multiple arguments and separates them with a space by default.

For example:

```python
name = "Ali"

age = 25

print("Name:", name, "Age:", age)
```

Output:

```text
Name: Ali Age: 25
```

The planner print statement helps you inspect the application's decision before the tool is executed.

---

## 9.13. Step 5 — Execute the selected MCP tool

```python
tool_result = await execute_tool(
    client,
    tool_name
)
```

This is the action stage of your AI agent.

Until this line, your application has only discovered tools and decided which tool should be executed.

Now it actually requests tool execution.

Suppose:

```python
tool_name = "roll_dice"
```

The call becomes:

```python
tool_result = await execute_tool(
    client,
    "roll_dice"
)
```

Inside your original `mcp_client.py`, you have:

```python
async def execute_tool(
    client,
    tool_name,
    arguments=None
):

    if arguments is None:

        arguments = {}

    result = await client.call_tool(
        tool_name,
        arguments
    )

    return result
```

Because `main()` does not provide an `arguments` parameter, its default value is `None`.

The helper changes it into an empty dictionary.

Therefore, the effective MCP tool call becomes:

```python
await client.call_tool(
    "roll_dice",
    {}
)
```

The MCP server receives the request and executes the registered Python function:

```python
@mcp.tool()
def roll_dice():

    """Roll a six-sided dice."""

    return random.randint(1, 6)
```

Suppose the generated result is `4`.

The MCP server returns that result to the client.

The client returns it to `main()`, where it is stored inside `tool_result`.

```text
agent.py
execute_tool(client, "roll_dice")
        |
        v
mcp_client.py
client.call_tool("roll_dice", {})
        |
        v
server.py
roll_dice()
        |
        v
server.py
random.randint(1, 6)
        |
        v
mcp_client.py
Receive MCP result object
        |
        v
agent.py
Store result in tool_result
```

The important lesson is that the LLM does not execute the Python function.

The LLM selects the tool when needed, while the MCP client and server perform the actual execution.

---

## 9.14. Extracting the actual tool result

```python
tool_text = tool_result.content[0].text
```

This is another very important Python expression.

When we were debugging your application, you received the following actual result:

```python
CallToolResult(
    content=[
        TextContent(
            type='text',
            text='11-12-2026 20:47:22',
            annotations=None,
            meta=None
        )
    ],
    structured_content=None,
    meta={
        'io.modelcontextprotocol/serverInfo': {
            'name': 'Time Server',
            'version': '4.1.4'
        }
    },
    data=None,
    is_error=False
)
```

Notice that the server does not simply return the date and time string to your application.

The returned value is wrapped inside an MCP result object containing different attributes.

### Understanding the result object's structure

```text
CallToolResult
│
├── content
│   │
│   └── [0]
│       │
│       └── TextContent
│           ├── type = "text"
│           ├── text = "11-12-2026 20:47:22"
│           ├── annotations = None
│           └── meta = None
│
├── structured_content = None
├── meta = Server information
├── data = None
└── is_error = False
```

### Step 1 — Access the complete object

```python
tool_result
```

Contains the complete `CallToolResult` object.

### Step 2 — Access the content attribute

```python
tool_result.content
```

Contains a list of content objects.

Conceptually:

```python
[
    TextContent(
        type="text",
        text="11-12-2026 20:47:22"
    )
]
```

### Step 3 — Retrieve the first content object

```python
tool_result.content[0]
```

Retrieves the first item from the list.

```python
TextContent(
    type="text",
    text="11-12-2026 20:47:22"
)
```

### Step 4 — Extract the text attribute

```python
tool_result.content[0].text
```

Retrieves:

```python
"11-12-2026 20:47:22"
```

### Interactive object extraction

**MCP result extraction**

| Step | Expression | Returned value | Data type |
|---:|---|---|---|
| 1/4 | `tool_result` | `CallToolResult(content=[TextContent(...)], structured_content=None, data=None, is_error=False)` | CallToolResult |
| 2/4 | `tool_result.content` | `[TextContent(type='text', text='11-12-2026 20:47:22')]` | list |
| 3/4 | `tool_result.content[0]` | `TextContent(type='text', text='11-12-2026 20:47:22')` | TextContent |
| 4/4 | `tool_result.content[0].text` | `11-12-2026 20:47:22` | str |

### Beginner-friendly equivalent code

Instead of writing the complete expression on one line:

```python
tool_text = tool_result.content[0].text
```

You could write:

```python
content_list = tool_result.content

first_content = content_list[0]

tool_text = first_content.text
```

Both versions perform exactly the same extraction.

### Understanding why this is important

Before:

```python
generate_response(user_request, tool_result)
```

The entire result object's string representation could be included in the LLM prompt.

Now:

```python
generate_response(user_request, tool_text)
```

Only the extracted text is supplied to the LLM.

| Variable | Data type | Contains |
|---|---|---|
| `tool_result` | MCP result object | Complete result and metadata |
| `tool_result.content` | List | Content objects |
| `tool_result.content[0]` | TextContent for these tools | First content object |
| `tool_text` | String | Actual extracted text |

This improves the clarity of the information provided to the response generator.

The current extraction assumes that the result contains at least one content item and that its first item is text. More general MCP applications should handle other content types and error results appropriately.

---

## 9.15. Understanding the debugging print statements

```python
print("Raw Tool Result:", tool_result)
```

Displays the complete MCP result object.

This is useful when you need to inspect the object structure and understand what the server returned.

```python
print("Extracted Tool Result:", tool_text)
```

Displays the actual extracted text.

For example:

```text
Extracted Tool Result: 11-12-2026 20:47:22
```

Finally:

```python
print("Data Type:", type(tool_text))
```

Uses Python's built-in `type()` function to inspect the data type.

Output:

```text
Data Type: <class 'str'>
```

### Additional examples of type()

```python
print(type("Hello"))

print(type(100))

print(type(10.5))

print(type([1, 2, 3]))

print(type({"name": "Ali"}))

print(type(None))
```

Output:

```text
<class 'str'>
<class 'int'>
<class 'float'>
<class 'list'>
<class 'dict'>
<class 'NoneType'>
```

### Why did we introduce these debugging statements?

Previously, you received this LLM response:

```text
Okay, I'm ready. Let's get started.
```

We needed to determine whether the issue existed in:

- MCP tool execution.
- Result extraction.
- LLM response generation.

The debugging output confirmed that the actual date and time had already been retrieved successfully.

Therefore, the problem was isolated to the response-generation stage.

This technique is called **print-based debugging and component isolation**.

---

## 9.16. Understanding password generation security

```python
if tool_name == "generate_password":

    print("Generated Password:", tool_text)

    return
```

This condition checks whether the executed tool is the password generator.

### Understanding the equality operator

```python
==
```

Checks whether two values are equal.

Example:

```python
tool_name = "generate_password"

print(tool_name == "generate_password")
```

Output:

```python
True
```

If:

```python
tool_name = "roll_dice"
```

Then:

```python
print(tool_name == "generate_password")
```

Output:

```python
False
```

### Difference between =, == and is

| Operator | Purpose | Example |
|---|---|---|
| `=` | Assigns a value | `tool_name = "roll_dice"` |
| `==` | Compares values | `tool_name == "roll_dice"` |
| `is` | Checks object identity | `tool_name is None` |

These are three different Python concepts used throughout your agent.

### Why return the password directly?

A generated password is already a complete result.

There is no need for an LLM to rewrite it.

Passing a password into an LLM prompt would unnecessarily expose the secret to the configured model endpoint.

Therefore:

```python
print("Generated Password:", tool_text)

return
```

Displays the password directly and skips the response-generation call.

```text
Time or dice tool          Password tool
      |                         |
      v                         v
Tool result                Generated password
      |                         |
      v                         v
generate_response()        Display directly
      |                         |
      v                         v
LLM response               return
      |                    No response-generation LLM call.
      v
Display answer
```

**Important security observation about your exact code:** You currently print the raw tool result and extracted text before checking whether the selected tool is `generate_password`.

Consequently, generated passwords are also exposed through these debugging print statements.

Although the password is not sent to the response-generation LLM, in a production application you should avoid printing or logging sensitive tool results unnecessarily.

---

## 9.17. Step 6 — Generate the final response

```python
final_answer = generate_response(
    user_request,
    tool_text
)
```

This calls the response-generation function we studied in Section 8.

Suppose:

```python
user_request = "roll_dice"

tool_text = "4"
```

Then the actual function call is:

```python
final_answer = generate_response(
    "roll_dice",
    "4"
)
```

The function constructs a prompt containing these values and sends it to the LLM.

The expected returned response is:

```python
final_answer = "You rolled a 4!"
```

### Understanding communication between functions

```text
execute_tool()
      |
      | Returns MCP result object
      v
main()
      |
      | Extracts tool_text
      v
generate_response(user_request, tool_text)
      |
      | Sends prompt to LLM
      v
LLM
      |
      | Returns generated message
      v
generate_response()
      |
      | Returns message content
      v
main()
      |
      v
final_answer
```

This is an excellent example of how Python functions communicate through arguments and return values.

## 9.18. Printing the final answer

```python
print()

print(final_answer)
```

The first statement creates a blank line.

The second displays the answer returned by the LLM.

For example:

```text
You rolled a 4!
```

Notice that:

```python
generate_response()
```

Generates and returns the answer.

While:

```python
print(final_answer)
```

Displays it.

These are separate responsibilities.

---

## 9.19. Step 7 — Understanding finally

```python
finally:

    await disconnect(client)
```

This ensures that the MCP connection is closed when execution leaves the `try` block.

There are three major situations to understand.

### Scenario 1 — Successful execution

```python
try:

    print("Application executed successfully.")

finally:

    print("Connection closed.")
```

Output:

```text
Application executed successfully.
Connection closed.
```

### Scenario 2 — An exception occurs

```python
try:

    result = 10 / 0

finally:

    print("Connection closed.")
```

The cleanup message is printed, and the exception continues to propagate.

### Scenario 3 — An early return occurs

```python
def example():

    try:

        print("Processing request.")

        return

    finally:

        print("Connection closed.")


example()
```

Output:

```text
Processing request.
Connection closed.
```

Even though the function executes `return`, the `finally` block runs before the function finishes.

This is particularly important in your application.

You have two early-return conditions inside the `try` block:

```python
if tool_name is None:

    return
```

And:

```python
if tool_name == "generate_password":

    return
```

In both situations, the `finally` block still executes.

### Interactive try/finally execution simulator

**Select an execution scenario**

| Scenario | try block | Execution status | finally | Outcome |
|---|---|---|---|---|
| Successful dice execution | Final answer displayed | Normal completion | `await disconnect(client)` | Connection cleanup attempted. Function finishes normally. |
| Invalid planner output | No valid tool selected | Early return | `await disconnect(client)` | Connection cleanup attempted. Function finishes normally. |
| Password generated | Password displayed | Early return | `await disconnect(client)` | Connection cleanup attempted. Function finishes normally. |
| LLM connection error | APIConnectionError raised | Exception | `await disconnect(client)` | Connection cleanup attempted. The original exception still propagates. |

This technique is called **resource cleanup**.

In your code, the `try` block starts after `connect()` succeeds. Therefore, this cleanup applies to operations performed after the connection has been established.

---

# 10. Understanding the application entry point

Your final code is:

```python
if __name__ == "__main__":

    asyncio.run(main())
```

## 10.1. Understanding __name__

`__name__` is a special variable provided automatically by Python.

Its value depends on how the Python file is executed.

Suppose your filename is:

```text
agent.py
```

If you execute:

```powershell
python .\agent.py
```

Python sets:

```python
__name__ = "__main__"
```

But if another Python file imports your module:

```python
import agent
```

Then, normally:

```python
__name__ = "agent"
```

### Comparison

| Execution method | Value of `__name__` |
|---|---|
| `python agent.py` | `"__main__"` |
| `import agent` | `"agent"` |

## 10.2. Understanding the condition

```python
if __name__ == "__main__":
```

This means that the following block should execute only when the Python file is run directly.

It prevents the application from automatically launching its `main()` workflow when the module is imported elsewhere.

However, statements outside this condition, such as `load_dotenv()` and the global OpenAI client initialization, still execute during a normal module import.

## 10.3. Understanding asyncio.run(main())

```python
asyncio.run(main())
```

Let's divide this expression into two parts.

```python
main()
```

Creates a coroutine object because `main` is an asynchronous function.

```python
asyncio.run(...)
```

Creates and manages an event loop, executes the coroutine, and closes the event loop when execution finishes.

```text
Execute python agent.py
          |
          v
__name__ == "__main__"
          |
          v
Condition becomes True
          |
          v
asyncio.run(main())
          |
          v
Create and manage event loop
          |
          v
Execute asynchronous main()
          |
          v
Complete application workflow
          |
          v
Close event loop
```

---

# 11. Complete execution simulation of your AI agent

Now that we have understood each line independently, we need to understand how all the functions communicate during actual execution.

## 11.1. Scenario 1 — User enters an exact tool name

Suppose the user enters:

```text
roll_dice
```

The following simulator represents one possible successful execution of your current code.

**Complete Python execution debugger**

| Step | Currently executing file | Function | Explanation | Current value or operation |
|---:|---|---|---|---|
| 1/14 | `agent.py` | `asyncio.run(main())` | Start the asynchronous application. | Event loop started |
| 2/14 | `mcp_client.py` | `connect()` | Establish the MCP server connection. | Connected client object |
| 3/14 | `mcp_client.py` | `discover_tools()` | Retrieve registered MCP tools. | current_time, roll_dice, generate_password |
| 4/14 | `agent.py` | `input()` | Receive the user's request. | `user_request = "roll_dice"` |
| 5/14 | `agent.py` | `planner()` | Extract available tool names using list comprehension. | `["current_time", "roll_dice", "generate_password"]` |
| 6/14 | `agent.py` | `if user_request in available_tools` | The exact tool name exists. Return without calling the LLM planner. | `tool_name = "roll_dice"` |
| 7/14 | `agent.py` | `if tool_name is None` | The condition is False. Continue execution. | Valid tool selected |
| 8/14 | `mcp_client.py` | `execute_tool()` | Send an MCP tool execution request. | `call_tool("roll_dice", {})` |
| 9/14 | `server.py` | `roll_dice()` | Generate an integer using random.randint(1, 6). | 4 |
| 10/14 | `agent.py` | `tool_result.content[0].text` | Extract the text from the MCP result object. | `tool_text = "4"` |
| 11/14 | `agent.py` | `if tool_name == "generate_password"` | The condition is False, so response generation continues. | False |
| 12/14 | `agent.py` | `generate_response()` | Send the user request and dice result to the LLM. | Expected response: "You rolled a 4!" |
| 13/14 | `agent.py` | `print(final_answer)` | Display the generated answer. | You rolled a 4! |
| 14/14 | `mcp_client.py` | `disconnect()` | Execute cleanup through the finally block. | Application complete |

### Expected terminal output

```text
Connected to MCP Server.

Available Tools
----------------
current_time
roll_dice
generate_password

User : roll_dice

Planner Selected: roll_dice

Raw Tool Result: CallToolResult(...)

Extracted Tool Result: 4

Data Type: <class 'str'>

You rolled a 4!
```

The dice result will vary, and the natural-language response depends on your configured LLM.

## 11.2. Scenario 2 — User enters a natural-language request

Suppose the user enters:

```text
What is the current time?
```

This time, the direct membership condition inside the planner becomes `False`.

The application needs the LLM to interpret the user's intention.

```text
User Request
"What is the current time?"
        |
        v
planner()
        |
        v
Check exact tool name
        |
        v
False
        |
        v
build_tool_descriptions()
        |
        v
Construct planner prompt
        |
        v
LLM Call 1
        |
        v
Expected selection: current_time
        |
        v
Validate tool name
        |
        v
execute_tool()
        |
        v
Receive actual system time
        |
        v
Extract tool_text
        |
        v
generate_response()
        |
        v
LLM Call 2
        |
        v
Final natural-language answer
        |
        v
disconnect()
```

The main difference is that this scenario requires two LLM calls instead of one, assuming the planner returns a valid tool name.

## 11.3. Scenario 3 — LLM returns an invalid tool name

Suppose the user enters:

```text
Please roll a dice.
```

The LLM incorrectly returns:

```text
tool: roll_dice
description: Roll a six-sided dice.
```

Your planner checks:

```python
if tool_name not in available_tools:
```

The condition becomes `True`.

It prints the invalid response and returns:

```python
None
```

Inside `main()`:

```python
if tool_name is None:

    print("No valid tool was selected.")

    return
```

The application stops before tool execution.

Then:

```python
finally:

    await disconnect(client)
```

Closes the MCP connection.

Expected terminal output:

```text
Invalid LLM output: 'tool: roll_dice\ndescription: Roll a six-sided dice.'

No valid tool was selected.
```

This is how your updated application prevents the original `Unknown tool` error.

## 11.4. Scenario 4 — User requests password generation

Suppose the user enters:

```text
generate_password
```

The exact tool name is found.

Therefore, the planner returns immediately without calling the LLM.

The MCP server generates a password using its default length of 12.

After result extraction, the condition:

```python
if tool_name == "generate_password":
```

Becomes `True`.

The application displays the password and returns.

The `finally` block still disconnects the MCP client.

In this scenario, your application does not make any LLM calls.

## 11.5. Comparing the number of LLM calls

| User request | Planner LLM call | Response LLM call | Total |
|---|---:|---:|---:|
| `current_time` | 0 | 1 | 1 |
| `roll_dice` | 0 | 1 | 1 |
| `generate_password` | 0 | 0 | 0 |
| What is the current time? | 1 | 1 | 2 |
| Roll a dice for me | 1 | 1 | 2 |
| Generate a password | 1 | 0 | 1 |
| Invalid planner output | 1 | 0 | 1 |

These counts assume successful execution and appropriate tool selection where relevant.

### Interactive LLM call simulator

**Input type:** Exact tool name / Natural language

**Requested action:** `roll_dice` / `current_time` / `generate_password` (or the natural-language requests below)

| Input type | Requested action | LLM planner returns a valid, appropriate tool name | Planner calls | Response calls | Total LLM calls |
|---|---|---|---:|---:|---:|
| Exact tool name | `roll_dice` | Not applicable | 0 | 1 | 1 |
| Exact tool name | `current_time` | Not applicable | 0 | 1 | 1 |
| Exact tool name | `generate_password` | Not applicable | 0 | 0 | 0 |
| Natural language | Roll a dice for me | Yes | 1 | 1 | 2 |
| Natural language | What is the current time? | Yes | 1 | 1 | 2 |
| Natural language | Generate a password | Yes | 1 | 0 | 1 |
| Natural language | Any of the above | No | 1 | 0 | 1 |

- Invalid planner output prevents tool execution.
- Password is returned directly without response generation.
- Direct tool selection bypasses the planner's LLM call.
- Both tool selection and response generation require an LLM call.

---

# 12. Understanding the improvements made during debugging

Your updated code is different from your original implementation because we introduced several reliability improvements.

## 12.1. Original versus updated planner

| Feature | Original planner | Updated planner |
|---|---|---|
| Extract available tool names | No | Yes |
| Direct tool-name matching | No | Yes |
| Clean user input | No | Yes |
| System message | No | Yes |
| Explicit temperature | No | Yes |
| Handle empty model content | No | Yes |
| Validate LLM output | No | Yes |
| Reject nonexistent tools | No | Yes |
| Debug invalid responses | No | Yes |
| Return `None` for invalid selection | No | Yes |

The most important improvement is that you no longer blindly trust the LLM's output.

## 12.2. Original versus updated main()

| Feature | Original main() | Updated main() |
|---|---|---|
| Connect to MCP server | Yes | Yes |
| Discover tools | Yes | Yes |
| Call planner | Yes | Yes |
| Validate planner return value | No | Yes |
| Extract actual tool text | No | Yes |
| Print debugging information | Limited | Yes |
| Bypass LLM for generated passwords | No | Yes |
| Resource cleanup using `finally` | No | Yes |

## 12.3. Remaining limitations of your current code

Although your code has run successfully, there are still some limitations that you should understand before moving toward production-ready Agentic AI applications.

| Limitation | Explanation |
|---|---|
| Tool arguments | The planner returns only tool names, not arguments. |
| Single-tool execution | Only one tool is executed per request. |
| Single user request | There is no conversational `while` loop. |
| Semantic validation | A wrong but existing tool name can pass validation. |
| Response validation | The LLM can still ignore or change the actual tool result. |
| Connection exceptions | `finally` closes the connection, but API exceptions are not caught. |
| Password logging | Debugging statements can display generated secrets. |
| Synchronous LLM calls | Model requests can block the asynchronous event loop. |
| Conversation memory | Previous messages are not stored or reused. |
| General MCP content handling | Result extraction assumes the first content item is text. |

For example, suppose the user requests:

```text
Generate a password containing 20 characters.
```

Even if the planner correctly selects:

```python
"generate_password"
```

Your application does not generate or pass:

```python
{"length": 20}
```

Therefore, the server uses its default password length of 12.

This would be a useful future improvement using structured LLM output and Pydantic.

Another important observation is that your latest `generate_response()` is still the version without factual-output validation. Although it may work successfully, the earlier grounding problem could recur.

These limitations are observations from the exact code you provided. I have not modified the code or independently executed it against your local Ollama model.

---

# 13. Important Agentic AI concepts implemented in your project

Your project is relatively small, but it implements several fundamental Agentic AI concepts manually.

| Agentic AI concept | Implementation |
|---|---|
| User intention | `user_request` |
| External capabilities | MCP tools |
| Dynamic tool discovery | `discover_tools()` |
| Tool representation | `build_tool_descriptions()` |
| Planning | `planner()` |
| Decision-making | Python conditions and LLM selection |
| Guardrails | Tool-name validation |
| Action | `execute_tool()` |
| Observation | `tool_result` |
| Result extraction | `tool_result.content[0].text` |
| Factual grounding | Providing `tool_text` to the LLM |
| Response generation | `generate_response()` |
| Orchestration | `main()` |
| Resource management | `try` and `finally` |

```text
User Goal
user_request
        |
        v
Plan
planner()
        |
        v
Validate
Python membership condition
        |
        v
Act
execute_tool()
        |
        v
Observe
tool_result / tool_text
        |
        v
Respond
generate_response()
        |
        v
Finish
disconnect()
```

Your current single-step agentic workflow for a supported request requiring response generation.

Your project is a foundational **single-step tool-using AI agent**.

It is not yet a complete iterative ReAct agent because it does not repeatedly plan, execute, observe and revise its decisions.

Nevertheless, you are learning the underlying logic that more advanced agent frameworks automate.

---

# 14. Python concepts you have learned through agent.py

| Python concept | Code example |
|---|---|
| Importing modules | `import asyncio` |
| Importing classes | `from openai import OpenAI` |
| Object creation | `client = OpenAI(...)` |
| Environment variables | `os.getenv("MODEL")` |
| Functions | `def planner(...)` |
| Function parameters | `user_request, tools` |
| Empty strings | `descriptions = ""` |
| For loops | `for tool in tools:` |
| String accumulation | `descriptions += ...` |
| F-strings | `f"{tool.name}"` |
| List comprehension | `[tool.name for tool in tools]` |
| Dictionaries | `{"role": "user", "content": prompt}` |
| Membership operators | `in`, `not in` |
| Equality operator | `==` |
| Identity operator | `is None` |
| Logical operators | `or ""` |
| String methods | `.strip()` |
| Object attributes | `tool.name` |
| List indexing | `content[0]` |
| Return statements | `return tool_name` |
| Early return | `return None` |
| Debugging | `print()`, `repr()`, `type()` |
| Variable scope | Global and local `client` |
| Async functions | `async def main()` |
| Await expressions | `await execute_tool(...)` |
| Resource cleanup | `try` and `finally` |
| Application entry point | `if __name__ == "__main__":` |

---

# 15. Self-assessment checklist

Before moving toward a more advanced MCP project, make sure you can independently explain the following concepts.

**Agent.py learning progress**

0 of 22 concepts understood — 0%

- [ ] I understand the difference between an LLM client and an MCP client.
- [ ] I understand why we use load_dotenv() and os.getenv().
- [ ] I understand how build_tool_descriptions() accumulates strings.
- [ ] I can write the list comprehension using a traditional for loop.
- [ ] I understand how the in and not in operators work.
- [ ] I understand why we use user_request.strip().
- [ ] I understand how an early return avoids an unnecessary LLM call.
- [ ] I understand the difference between system and user messages.
- [ ] I understand response.choices[0].message.content.
- [ ] I understand why we use the or operator with an empty string.
- [ ] I understand why the planner returns None for invalid tool names.
- [ ] I understand the difference between None and the string NONE.
- [ ] I understand how main() handles an invalid planner response.
- [ ] I understand how MCP tools are executed.
- [ ] I understand tool_result.content[0].text.
- [ ] I understand how generate_response() uses factual tool results.
- [ ] I understand why password generation bypasses the LLM.
- [ ] I understand local and global variable scope.
- [ ] I understand how try and finally manage resource cleanup.
- [ ] I understand asyncio.run(main()).
- [ ] I can explain how the complete application communicates across all files.
- [ ] I understand the remaining limitations of the current agent.

---

# 16. Recommended next learning milestone

I recommend that you first master this version of `agent.py` before introducing additional frameworks.

Your next learning phases could be:

| Phase | Learning objective |
|---|---|
| Phase 1 | Understand the current `agent.py` completely. |
| Phase 2 | Practice Python conditions, loops and list comprehension independently. |
| Phase 3 | Implement structured planner output using Pydantic. |
| Phase 4 | Generate dynamic tool names and arguments. |
| Phase 5 | Add response validation and exception handling. |
| Phase 6 | Implement conversational loops and multiple tool calls. |
| Phase 7 | Integrate MCP with LangChain. |
| Phase 8 | Integrate MCP with LangGraph. |
| Phase 9 | Integrate a RAG retrieval tool through MCP. |
| Phase 10 | Build a production-oriented Agentic AI application with FastAPI. |

**The most important lesson from your entire debugging experience is that building an AI agent is not simply about calling an LLM.**

It requires ordinary Python logic, reliable tool execution, validation, error handling, resource management and controlled communication between different components.

Your updated `agent.py` demonstrates the foundations of all these concepts without relying on LangChain or LangGraph. Mastering this implementation will make it much easier to understand how those frameworks work internally.
