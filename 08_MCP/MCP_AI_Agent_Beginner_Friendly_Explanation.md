# 1. Project overview — AI Agent with MCP

Your project contains four Python files.

| File | Responsibility |
|---|---|
| `server(4).py` | Creates the MCP server and registers tools. |
| `mcp_client(2).py` | Connects to the MCP server, discovers and executes tools. |
| `test_client.py` | Tests MCP communication without an LLM. |
| `agent(4).py` | Uses an LLM to select tools and generate responses. |

## 1.1. Recommended learning sequence

Although `agent.py` is the main application, we should not start with it.

```text
01  server.py
    Tool creation and MCP Server fundamentals
        ↓
02  mcp_client.py
    Client connection, async/await and tool execution
        ↓
03  test_client.py
    Testing communication without artificial intelligence
        ↓
04  agent.py
    LLM planning, tool selection and response generation
```

This sequence will help you understand every component independently before combining them into a complete AI agent.

## 1.2. Complete project architecture

```text
                    User
                 "Roll a dice"
                      ↓
              +----------------------+       +-------------+
              | agent.py             |       | LLM         |
              | Planner / Tool       | <---> | OpenAI SDK  |
              | selection            |       | e.g. Ollama |
              | Response generation  |       +-------------+
              +----------------------+
                      ↕
              +----------------------+       +------------------+
              | mcp_client.py        |       | test_client.py   |
              | Connect • Discover   | <---- | Independent test |
              | • Execute            |       +------------------+
              | Disconnect           |
              +----------------------+
                      ↕ MCP protocol
              +--------------------------------------+
              | server.py — FastMCP                  |
              | current_time()                       |
              | roll_dice()                          |
              | generate_password(length=12)         |
              +--------------------------------------+
```

The agent communicates with the LLM for decision-making and with the MCP server for tool execution.

## 1.3. Concepts you will learn from this project

| Category | Learning concepts |
|---|---|
| Python fundamentals | Functions, variables, conditions, loops, strings |
| Intermediate Python | Decorators, type hints, default arguments, generator expressions |
| Object-oriented Python | Classes, objects, methods, attributes |
| Asynchronous Python | `async`, `await`, event loops, coroutines |
| MCP | Server, client, tool registration, tool discovery, tool execution |
| LLM integration | OpenAI SDK, model configuration, API responses |
| Prompt engineering | Dynamic prompts, instructions, tool descriptions |
| Agentic AI | Planning, decision-making, actions, observations |
| Software engineering | Modular architecture, testing, separation of responsibilities |
| Security | Environment variables, secure random generation |

---

# 2. Recommended project folder structure

The uploaded files contain numeric suffixes. Your imports and client configuration expect the original filenames, so rename them accordingly.

```text
mcp-ai-agent/
│
├── server.py
├── mcp_client.py
├── test_client.py
├── agent.py
│
├── .env
├── .gitignore
└── pyproject.toml
```

The `.env`, `.gitignore`, and `pyproject.toml` files are my recommended additions; they were not included in your uploads.

# 3. Understanding MCP before starting the code

MCP stands for **Model Context Protocol**.

It provides a standardized way for AI applications to communicate with external tools and other supported resources.

Imagine you ask an LLM:

> What is the current time?

The LLM does not necessarily have access to a live system clock. However, a Python function can retrieve the current time.

```python
def current_time():
    return datetime.now()
```

Using MCP, you can expose this Python function as a tool that an AI application can discover and execute.

The LLM selects the appropriate tool, but Python and the MCP client perform the actual execution.

```text
User
What is the current time?
        ↓
AI Agent + LLM
Selects: current_time
        ↓
MCP Client
Sends the tool execution request
        ↓
MCP Server
Executes current_time()
        ↓
Tool result → Agent → User
The current time is 10:30 AM.
```

Illustrative execution example.

The important point is that MCP is not an LLM, and it is not itself an AI agent. It is a communication protocol that helps applications access external capabilities in a standardized manner.

---

# Phase 1 — MCP Server (`server.py`)

**Difficulty:** Beginner

**Learning objective:** Understand how ordinary Python functions are converted into MCP tools.

Your server exposes three tools: `current_time`, `roll_dice`, and `generate_password`. (Source: `server(4).py`, lines 1–53.)

## 1.1. Complete original code

```python
from datetime import datetime

from fastmcp import FastMCP

mcp = FastMCP("Time Server")

@mcp.tool()
def current_time():
    """Return the current date and time."""

    return datetime.now().strftime(
        "%d-%m-%Y %H:%M:%S"
    )


import random

@mcp.tool()
def roll_dice():
    """Roll a six-sided dice."""

    return random.randint(1,6)


import secrets
import string

@mcp.tool()
def generate_password(length: int = 12):
    """
    Generate a secure password.
    """

    alphabet = (
        string.ascii_letters
        + string.digits
        + string.punctuation
    )

    return "".join(
        secrets.choice(alphabet)
        for _ in range(length)
    )


if __name__ == "__main__":
    print("Starting MCP server..")
    mcp.run()
```

I have only adjusted some blank lines for readability. The original programming logic is preserved.

## 1.2. Importing datetime

```python
from datetime import datetime
```

Python provides a built-in module called `datetime`, which contains classes for working with dates and times.

Here, you are importing the `datetime` class from the `datetime` module.

```text
datetime module
│
├── datetime class  ← We import this
├── date class
├── time class
├── timedelta class
└── timezone class
```

Example:

```python
from datetime import datetime

current = datetime.now()

print(current)
```

Example output:

```text
2026-12-11 10:30:45.123456
```

The `.now()` method retrieves the current local date and time of the machine running the code.

## 1.3. Importing FastMCP

```python
from fastmcp import FastMCP
```

`fastmcp` is an external Python package that simplifies the development of MCP servers and clients.

`FastMCP` is a class provided by this package.

| Python component | Meaning |
|---|---|
| `fastmcp` | Python package |
| `FastMCP` | Class |
| `mcp` | Object created from the class |

## 1.4. Creating the MCP server

```python
mcp = FastMCP("Time Server")
```

This line creates an instance of the `FastMCP` class.

Breaking it down:

```python
mcp
```

This is a variable that stores the MCP server object.

```python
FastMCP(...)
```

This creates the server object by calling the class constructor.

```python
"Time Server"
```

This is the name assigned to the MCP server.

It is simply a descriptive name. It does not restrict the server to time-related tools.

```text
FastMCP Class
Server blueprint
        ↓
FastMCP("Time Server")
        ↓
mcp object
Name: Time Server
```

At this point, you have created the server object, but it has not started running yet.

## 1.5. Understanding the MCP decorator

```python
@mcp.tool()
```

This is one of the most important lines in the entire project.

In Python, a decorator is a mechanism that adds functionality to a function or class.

Consider an ordinary Python function:

```python
def current_time():
    return datetime.now()
```

This function exists inside your Python program, but an MCP client cannot automatically discover it.

Now add the decorator:

```python
@mcp.tool()
def current_time():
    return datetime.now()
```

FastMCP registers this function as an MCP tool.

| Without decorator | With decorator |
|---|---|
| Python function | `@mcp.tool()` |
| `current_time()` | `current_time()` |
| Not automatically registered as an MCP tool | Registered and discoverable through MCP |

FastMCP can use information from your Python function to construct its tool metadata.

| Python function component | MCP purpose |
|---|---|
| Function name | Tool name |
| Docstring | Tool description |
| Function parameters | Tool inputs |
| Type hints | Input schema information |
| Return value | Tool execution result |

This automatic conversion is one of the main advantages of using FastMCP.

## 1.6. First MCP tool — Current time

```python
@mcp.tool()
def current_time():

    """Return the current date and time."""

    return datetime.now().strftime(
        "%d-%m-%Y %H:%M:%S"
    )
```

### Line-by-line explanation

```python
def current_time():
```

- `def` is the Python keyword used to define a function.
- `current_time` is the function name.
- `()` means the function does not require any arguments.
- `:` indicates the beginning of the function body.

```python
"""Return the current date and time."""
```

This is called a docstring.

A docstring describes the purpose of a Python function.

In this project, it is particularly important because FastMCP uses it as the tool description, and your AI planner later reads that description to understand when the tool should be selected.

```python
datetime.now()
```

This retrieves the current local date and time as a `datetime` object.

```python
.strftime(...)
```

`strftime` converts a datetime object into a formatted string.

```python
"%d-%m-%Y %H:%M:%S"
```

These are formatting directives.

| Directive | Meaning | Example |
|---|---|---|
| `%d` | Day | 11 |
| `%m` | Month | 12 |
| `%Y` | Four-digit year | 2026 |
| `%H` | Hour, 24-hour format | 14 |
| `%M` | Minute | 30 |
| `%S` | Second | 45 |

Example output:

```text
11-12-2026 14:30:45
```

### Interactive datetime formatting example

Sample datetime: December 11, 2026, 14:30:45

| Option | Format string | Output |
|---|---|---|
| Full date and time | `%d-%m-%Y %H:%M:%S` | 11-12-2026 14:30:45 |
| Date only | `%d-%m-%Y` | 11-12-2026 |
| Time only | `%H:%M:%S` | 14:30:45 |
| 12-hour format | `%I:%M:%S %p` | 02:30:45 PM |
| Year only | `%Y` | 2026 |

Finally:

```python
return datetime.now().strftime(...)
```

The `return` keyword sends the formatted string back to whoever called the function.

In this project, the result is returned through the MCP server to the MCP client.

## 1.7. Second MCP tool — Roll dice

```python
import random

@mcp.tool()
def roll_dice():

    """Roll a six-sided dice."""

    return random.randint(1,6)
```

### Line-by-line explanation

```python
import random
```

`random` is a built-in Python module used to generate pseudorandom values.

```python
@mcp.tool()
```

Registers the following function as an MCP tool.

```python
def roll_dice():
```

Defines a function named `roll_dice` that does not require any arguments.

```python
"""Roll a six-sided dice."""
```

Describes the purpose of the tool. The AI planner uses this description when deciding which tool to execute.

```python
random.randint(1,6)
```

The `randint()` method generates a random integer between the two supplied numbers, including both endpoints.

```text
Minimum value = 1
Maximum value = 6

Possible values = 1, 2, 3, 4, 5, 6
```

```python
return random.randint(1,6)
```

Returns the generated integer.

### Interactive simulation

```text
+-------+
| ●     |
|   ●   |
|     ● |
+-------+
Returned value: 3
random.randint(1, 6)

Roll dice → 1, 2, 3, 4, 5, or 6
Roll history: No rolls yet
```

This is a browser-based simulation of the Python function. It does not call your actual MCP server.

### Additional Python practice

```python
import random

for i in range(5):
    result = random.randint(1, 6)
    print(result)
```

Here, the `for` loop executes the random-number generation five times.

Possible output:

```text
3
6
2
1
4
```

## 1.8. Third MCP tool — Generate password

This tool introduces several important Python programming concepts.

```python
import secrets
import string

@mcp.tool()
def generate_password(length: int = 12):

    """
    Generate a secure password.
    """

    alphabet = (
        string.ascii_letters
        + string.digits
        + string.punctuation
    )

    return "".join(
        secrets.choice(alphabet)
        for _ in range(length)
    )
```

### Understanding the imports

```python
import secrets
```

`secrets` is a built-in Python module designed for security-sensitive random generation, such as passwords and authentication tokens.

```python
import string
```

`string` is a built-in module that provides useful string constants and utilities.

### Difference between random and secrets

| Feature | `random` | `secrets` |
|---|---|---|
| Random numbers | Yes | Yes |
| Games and simulations | Suitable | Can be used, but unnecessary |
| Password generation | Not recommended | Recommended |
| Cryptographic randomness | No | Yes |

The project correctly uses `random` for dice rolling and `secrets` for password generation.

### Understanding the function parameter

```python
def generate_password(length: int = 12):
```

This single line contains three concepts.

| Component | Meaning |
|---|---|
| `length` | Parameter name |
| `: int` | Type hint indicating an integer |
| `= 12` | Default argument value |

If you call the function without passing an argument:

```python
generate_password()
```

Python uses the default length of 12.

If you call:

```python
generate_password(8)
```

Python uses 8 instead of 12.

| Function call | Value of length |
|---|---:|
| `generate_password()` | 12 |
| `generate_password(5)` | 5 |
| `generate_password(8)` | 8 |
| `generate_password(20)` | 20 |

FastMCP also uses the type hint and default value to describe the tool's input schema.

A Python type hint alone does not enforce input validation when calling an ordinary Python function directly.

### Understanding the alphabet variable

```python
alphabet = (
    string.ascii_letters
    + string.digits
    + string.punctuation
)
```

Let's understand each component individually.

```python
string.ascii_letters
```

Contains lowercase and uppercase English letters.

```text
abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ
```

Total: 52 characters.

```python
string.digits
```

Contains the ten numeric digits.

```text
0123456789
```

```python
string.punctuation
```

Contains 32 ASCII punctuation characters, such as:

```text
! @ # $ % ^ & * ( ) _ + - =
```

The `+` operator combines the three strings into one large string.

**Password character pool**

| Character pool | Count |
|---|---:|
| Uppercase and lowercase letters | 52 |
| Digits | 10 |
| Punctuation | 32 |
| **Total available characters** | **94** |

The function will randomly select characters from this pool.

### Understanding secrets.choice()

```python
secrets.choice(alphabet)
```

This selects one character securely and randomly from the `alphabet` string.

Example:

```python
import secrets

alphabet = "ABC123"

print(secrets.choice(alphabet))
```

Possible output:

```text
B
```

Only one character is returned each time.

### Understanding range()

```python
range(length)
```

Suppose:

```python
length = 5
```

Then:

```python
range(length)
```

Represents the sequence:

```text
0, 1, 2, 3, 4
```

The purpose of `range()` in this function is to repeat the character selection process the specified number of times.

### Understanding the underscore variable

```python
for _ in range(length)
```

Normally, we write:

```python
for i in range(5):
    print(i)
```

However, in password generation, we do not need to use the loop variable.

We only want to repeat an operation five times.

```python
for _ in range(5):
    print("Select a random character")
```

The underscore `_` is a Python naming convention indicating that the variable is intentionally unused.

### Understanding the generator expression

```python
secrets.choice(alphabet)
for _ in range(length)
```

This is the body of a generator expression.

It generates one randomly selected character for each iteration.

Suppose the length is 5.

| Iteration | Randomly selected character |
|---:|---|
| 0 | A |
| 1 | 7 |
| 2 | # |
| 3 | p |
| 4 | K |

The generator produces the characters one at a time.

### Understanding the join() method

```python
"".join(...)
```

The `join()` method combines multiple strings into one string.

Example:

```python
characters = ["A", "7", "#", "p", "K"]

password = "".join(characters)

print(password)
```

Output:

```text
A7#pK
```

The empty string `""` indicates that no separator should be inserted between the characters.

Compare the following:

```python
characters = ["A", "B", "C"]

print("".join(characters))
print("-".join(characters))
print(" ".join(characters))
```

Output:

```text
ABC
A-B-C
A B C
```

### Complete password generation logic

```python
return "".join(
    secrets.choice(alphabet)
    for _ in range(length)
)
```

```text
length = 5
Number of characters to generate
        ↓
range(5)
Repeat the selection 5 times
        ↓
  0   1   2   3   4
 [A] [7] [#] [p] [K]
        ↓
"".join(...)
        ↓
A7#pK
Illustrative result, not a password to use
```

### Beginner-friendly equivalent using a traditional for loop

Because you are learning Python, I recommend understanding the longer version before using the shorter generator expression.

```python
def generate_password(length: int = 12):

    alphabet = (
        string.ascii_letters
        + string.digits
        + string.punctuation
    )

    characters = []

    for _ in range(length):

        random_character = secrets.choice(alphabet)

        characters.append(random_character)

    password = "".join(characters)

    return password
```

Both versions implement the same character-selection logic.

The longer version uses a list and an explicit loop. Your original version uses a generator expression.

## 1.9. Starting the MCP server

```python
if __name__ == "__main__":
    print("Starting MCP server..")
    mcp.run()
```

### Understanding `__name__`

`__name__` is a special variable automatically provided by Python.

Its value depends on how the Python file is being used.

| Scenario | Value of `__name__` |
|---|---|
| Execute `python server.py` directly | `"__main__"` |
| Import using `import server` | `"server"` |

```python
if __name__ == "__main__":
```

This condition means:

Execute the following block only when this file is being run directly.

```python
print("Starting MCP server..")
```

Displays a startup message.

One potential issue is that an MCP server communicating over standard input/output should avoid ordinary debug messages on standard output, because that stream may be reserved for MCP messages. Logging to standard error is preferable.

```python
mcp.run()
```

Starts the MCP server so that it can receive and process MCP requests.

Creating the object and starting the server are different operations.

```text
FastMCP("Time Server")
        │
        ▼
Create server object
        │
        ▼
Register tools using @mcp.tool()
        │
        ▼
mcp.run()
        │
        ▼
Server starts processing MCP requests
```

## 1.10. Final understanding of server.py

After understanding this file, you should know that the MCP server is responsible for maintaining and exposing a collection of tools.

**MCP Server — Time Server**

| Tool | Input | Output |
|---|---|---|
| **current_time** | None | String |
| **roll_dice** | None | Integer |
| **generate_password** | length (default 12) | String |

Notice that there is no LLM involved in `server.py`. The server only exposes and executes Python functions.

---

# Phase 2 — MCP Client (`mcp_client.py`)

**Difficulty:** Beginner to intermediate

**Learning objective:** Understand how a Python application establishes a connection with an MCP server, retrieves available tools, and executes them.

This file contains four reusable asynchronous functions: `connect`, `disconnect`, `discover_tools`, and `execute_tool`. (Source: `mcp_client(2).py`, lines 1–67.)

## 2.1. Complete original code

```python
from fastmcp import Client


async def connect():
    """
    Connect to the MCP Server.
    """

    client = Client("server.py")

    await client.__aenter__()

    print("Connected to MCP Server.")

    return client


async def disconnect(client):
    """
    Close the MCP connection.
    """

    await client.__aexit__(
        None,
        None,
        None
    )


async def discover_tools(client):
    """
    Retrieve all tools from the server.
    """

    tools = await client.list_tools()

    return tools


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

## 2.2. Understanding client-server architecture

Before understanding the code, you need to understand the difference between a client and a server.

| MCP Client | MCP Server |
|---|---|
| Initiates requests | Processes requests |
| Discovers tools | Exposes tools |
| Requests tool execution | Executes tools |
| Receives results | Returns results |

```text
MCP Client                          MCP Server
     |                                  |
     |----------- list_tools() -------->|
     |<--------- Available tools -------|
     |                                  |
     |----------- call_tool() --------->|
     |<---------- Tool result ----------|
     |                                  |
```

The client does not need to implement the original dice, time, or password generation logic. All of that logic exists on the server.

## 2.3. Importing the Client class

```python
from fastmcp import Client
```

This imports the `Client` class from the FastMCP package.

Previously, in `server.py`, you imported:

```python
from fastmcp import FastMCP
```

The distinction is important.

| Class | Purpose |
|---|---|
| `FastMCP` | Creates an MCP server |
| `Client` | Creates an MCP client that communicates with a server |

## 2.4. Understanding asynchronous programming

Before explaining the `connect()` function, you need to understand two Python keywords.

```python
async
await
```

### Synchronous programming

In synchronous programming, a blocking operation must finish before execution moves to the next statement in that flow.

```python
import time

def perform_task():

    print("Task started")

    time.sleep(3)

    print("Task completed")

perform_task()
```

Python waits for the blocking sleep operation to finish before executing the next line.

### Asynchronous programming

```python
import asyncio

async def perform_task():

    print("Task started")

    await asyncio.sleep(3)

    print("Task completed")
```

The asynchronous function can suspend its execution while waiting, allowing the event loop to work on other scheduled tasks.

**Synchronous vs asynchronous execution**

```text
Synchronous tasks
[       Task A       ][       Task B       ]

Asynchronous I/O tasks
[A][       Await I/O       ][A]
   [B][       Await I/O       ][B]

-----------------------------------------> Time
```

Illustrative overlapping I/O tasks. Async does not automatically make every operation concurrent.

MCP communication involves waiting for responses from another process or service. Therefore, asynchronous programming is useful here.

However, your project awaits its MCP operations sequentially. It does not currently execute multiple tool requests concurrently.

## 2.5. First function — connect()

```python
async def connect():
```

This defines an asynchronous function named `connect`.

Unlike a regular function, calling an async function produces a coroutine object, which needs to be awaited or scheduled to execute.

For example:

```python
client = await connect()
```

### Docstring

```python
"""
Connect to the MCP Server.
"""
```

Describes the purpose of the function.

### Creating the client object

```python
client = Client("server.py")
```

Here:

- `Client` is the imported class.
- `"server.py"` identifies the Python MCP server script.
- `client` stores the newly created client object.

With this local Python-script configuration, FastMCP is intended to launch and communicate with the server process over standard input/output (stdio).

The `"server.py"` path is why you must rename `server(4).py` to `server.py` and run the project from an appropriate working directory.

### Opening the connection

```python
await client.__aenter__()
```

This is an advanced Python concept called an asynchronous context manager.

The special method:

```python
__aenter__()
```

Is responsible for entering an asynchronous context. In this case, that involves opening the MCP client connection.

The `await` keyword allows Python to wait for the asynchronous setup operation.

Normally, an asynchronous context manager is used like this:

```python
async with Client("server.py") as client:

    tools = await client.list_tools()
```

Python automatically calls the appropriate entry and exit methods.

Your project manually calls those methods because the connection needs to remain open across several separate helper functions.

### Printing the connection status

```python
print("Connected to MCP Server.")
```

This statement executes after the previous awaited connection operation has completed successfully.

### Returning the client

```python
return client
```

Returns the connected client object to the calling function.

For example:

```python
client = await connect()
```

The caller can now use that object to discover and execute tools.

## 2.6. Second function — disconnect()

```python
async def disconnect(client):
```

This function accepts an existing client object as its argument.

It is responsible for closing that connection.

```python
await client.__aexit__(
    None,
    None,
    None
)
```

`__aexit__()` is the asynchronous context manager's exit method.

An asynchronous context manager normally receives three exception-related arguments when it exits.

| Argument | Meaning |
|---|---|
| First | Exception type |
| Second | Exception value |
| Third | Exception traceback |

Your code supplies `None` for all three arguments, indicating a normal exit to the method.

This is intended to close the connection and release its associated resources.

### Understanding the client lifecycle

```text
Client created
Client("server.py")
        ↓
Connection opened
await client.__aenter__()
        ↓
Client in use
Discover and execute tools
        ↓
Connection closed
await client.__aexit__(None, None, None)
```

## 2.7. Third function — discover_tools()

```python
async def discover_tools(client):
```

Defines an asynchronous function that receives the connected MCP client.

```python
"""
Retrieve all tools from the server.
"""
```

The docstring describes the purpose of the function.

```python
tools = await client.list_tools()
```

This is the main operation.

`client.list_tools()` sends a request to the MCP server to retrieve its available tool definitions.

The server responds with information about its registered tools.

Conceptually, the returned information resembles:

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

This is a simplified representation for learning purposes. The actual returned objects also contain tool metadata, including input schema information.

```python
return tools
```

Returns the list of tool objects to the caller.

### Why is tool discovery important?

Imagine that you add another function to `server.py`.

```python
@mcp.tool()
def add_numbers(a: int, b: int):
    """Add two numbers."""

    return a + b
```

The MCP client does not need a separate hardcoded list of available tools.

The next time it performs tool discovery, it can retrieve the additional tool.

This is an important concept called **dynamic tool discovery**.

## 2.8. Fourth function — execute_tool()

```python
async def execute_tool(
    client,
    tool_name,
    arguments=None
):
```

This asynchronous function accepts three parameters.

| Parameter | Purpose |
|---|---|
| `client` | Connected MCP client object |
| `tool_name` | Name of the tool to execute |
| `arguments` | Dictionary containing tool inputs |

### Understanding the default argument

```python
arguments=None
```

This makes the `arguments` parameter optional.

For example:

```python
await execute_tool(client, "roll_dice")
```

In this scenario, `arguments` automatically becomes `None`.

But you can also supply arguments:

```python
await execute_tool(
    client,
    "generate_password",
    {"length": 20}
)
```

In this scenario, `arguments` contains a dictionary.

### Understanding the condition

```python
if arguments is None:

    arguments = {}
```

This checks whether the caller provided any arguments.

If no arguments were provided, the function creates an empty dictionary.

| Initial arguments | Condition | Final arguments |
|---|---|---|
| `None` | True | `{}` |
| `{"length": 8}` | False | `{"length": 8}` |
| `{"length": 20}` | False | `{"length": 20}` |
| `{}` | False | `{}` |

### Why not directly use an empty dictionary?

You might wonder why the developer did not write:

```python
async def execute_tool(
    client,
    tool_name,
    arguments={}
):
```

This is because dictionaries are mutable Python objects.

A mutable default argument can be shared between multiple function calls if it is modified.

Using:

```python
arguments=None
```

And then:

```python
if arguments is None:
    arguments = {}
```

Avoids that common Python programming problem.

### Executing the tool

```python
result = await client.call_tool(
    tool_name,
    arguments
)
```

The `call_tool()` method sends the tool name and its arguments to the MCP server.

Suppose you call:

```python
await execute_tool(
    client,
    "generate_password",
    {"length": 8}
)
```

Internally:

```python
tool_name = "generate_password"

arguments = {"length": 8}
```

Therefore, the MCP operation becomes:

```python
result = await client.call_tool(
    "generate_password",
    {"length": 8}
)
```

The server receives the request and executes the registered password tool with a length of 8.

### Interactive tool execution demonstration

Choose an MCP tool:

- `current_time`
- `roll_dice`
- `generate_password`

Password length: 8 (range 1–32)

| MCP client call | Equivalent server function execution |
|---|---|
| `await client.call_tool("current_time", {})` | `current_time()` |
| `await client.call_tool("roll_dice", {})` | `roll_dice()` |
| `await client.call_tool("generate_password", {"length": 8})` | `generate_password(length=8)` |

This demonstration shows argument mapping without running your server.

Finally:

```python
return result
```

Returns the MCP tool execution result object to the calling function.

This result may contain text content, structured content, or other supported result information. It is not necessarily just the original Python string or integer.

## 2.9. Complete client execution flow

```text
connect()
    │
    ▼
Create and connect MCP client
    │
    ▼
discover_tools(client)
    │
    ▼
Retrieve tool definitions
    │
    ▼
execute_tool(client, tool_name, arguments)
    │
    ▼
Receive tool result
    │
    ▼
disconnect(client)
```

The important architectural concept here is **separation of responsibilities**.

The server is responsible for the tools. The client is responsible for communicating with the server.

---

# Phase 3 — Test Client (`test_client.py`)

**Difficulty:** Beginner

**Learning objective:** Understand how to test MCP functionality independently before integrating an LLM.

This is an extremely important file from a software engineering perspective. It helps you isolate MCP communication problems from AI model problems.

## 3.1. Complete original code

```python
import asyncio

from mcp_client import *


async def main():

    client = await connect()

    tools = await discover_tools(
        client
    )

    print()

    print("Available Tools")

    print("----------------")

    for tool in tools:

        print(tool.name)

    print()

    result = await execute_tool(
        client,
        "roll_dice"
    )

    print("Dice Result:", result.content[0].text)

    await disconnect(
        client
    )


asyncio.run(main())
```

This file connects to the server, discovers the tools, executes `roll_dice`, prints the result, and closes the connection. (Source: `test_client.py`, lines 1–41.)

## 3.2. Importing asyncio

```python
import asyncio
```

`asyncio` is a built-in Python module for asynchronous programming.

It provides functionality for creating and managing event loops, coroutines, tasks, and asynchronous operations.

You need it because your MCP client functions are asynchronous.

## 3.3. Importing client functions

```python
from mcp_client import *
```

The asterisk `*` imports the public names from the module, subject to Python's import rules.

In this file, the important imported functions are:

```python
connect
disconnect
discover_tools
execute_tool
```

A clearer alternative is to import only what is required.

```python
from mcp_client import (
    connect,
    disconnect,
    discover_tools,
    execute_tool
)
```

This makes the dependencies of the file more explicit.

Your `agent.py` already uses this better import style.

## 3.4. Defining the main function

```python
async def main():
```

This function is the central coordinator of the test application.

All the steps are placed inside an asynchronous function because they use `await`.

## 3.5. Connecting to the MCP server

```python
client = await connect()
```

This executes the `connect()` function from `mcp_client.py`.

Internally, the following happens:

```text
test_client.py
      │
      ▼
connect()
      │
      ▼
Client("server.py")
      │
      ▼
await client.__aenter__()
      │
      ▼
Return connected client
```

The returned object is stored in the local variable `client`.

## 3.6. Discovering available tools

```python
tools = await discover_tools(
    client
)
```

The connected client is passed to the `discover_tools()` function.

This helper internally executes:

```python
tools = await client.list_tools()
```

The returned list is stored in the `tools` variable.

## 3.7. Printing available tools

```python
print()

print("Available Tools")

print("----------------")
```

These statements only format the terminal output.

The empty `print()` generates a blank line.

```python
for tool in tools:

    print(tool.name)
```

This is a standard Python `for` loop.

Suppose the list contains three tool objects.

| Iteration | Current tool | Printed value |
|---:|---|---|
| 1 | First tool object | `current_time` |
| 2 | Second tool object | `roll_dice` |
| 3 | Third tool object | `generate_password` |

### Understanding object attributes

```python
tool.name
```

The dot notation accesses the `name` attribute of the tool object.

It is conceptually similar to:

```python
class Tool:

    def __init__(self, name):
        self.name = name
```

Creating an object:

```python
tool = Tool("roll_dice")

print(tool.name)
```

Output:

```text
roll_dice
```

Your actual tool objects are supplied by the MCP library.

## 3.8. Executing the dice tool

```python
result = await execute_tool(
    client,
    "roll_dice"
)
```

Here, the tool name is hardcoded.

There is no AI model selecting the tool.

You are manually instructing the client to execute `roll_dice`.

Because you did not provide any arguments, the helper function changes `None` into an empty dictionary.

The effective tool call is:

```python
await client.call_tool(
    "roll_dice",
    {}
)
```

The MCP server executes:

```python
random.randint(1, 6)
```

And returns the result.

## 3.9. Understanding result.content[0].text

```python
print("Dice Result:", result.content[0].text)
```

This is the most important Python expression in this file.

It combines object attribute access, list indexing, and another attribute access.

Consider a simplified representation of the result:

```python
result.content = [
    TextContent(text="4")
]
```

Now break the expression into smaller parts.

```text
Step 1 — Result object
result
Contains the MCP response information.
        ↓
Step 2 — Access content
result.content
[TextContent(text="4")]
        ↓
Step 3 — Select first item
result.content[0]
TextContent(text="4")
        ↓
Step 4 — Retrieve text attribute
result.content[0].text
"4"
```

`[0]` means select the first item from the list, because Python indexing starts at zero.

`.text` accesses the text attribute of that item.

The final printed output could be:

```text
Dice Result: 4
```

The code assumes that the result has at least one content item and that the first item has a `text` attribute. This is appropriate to test the expected dice response but is not general error handling for every possible MCP tool response.

## 3.10. Disconnecting the client

```python
await disconnect(
    client
)
```

Passes the connected client to the `disconnect()` function.

That function closes the MCP connection.

This is important because an open connection may hold system resources or an active server subprocess.

## 3.11. Understanding asyncio.run()

```python
asyncio.run(main())
```

Let's divide this into two parts.

```python
main()
```

Creates a coroutine object because `main` was defined using `async def`.

```python
asyncio.run(...)
```

Creates and manages an event loop to execute that coroutine and closes the loop when execution finishes.

If you execute the file from the terminal:

```bash
uv run python test_client.py
```

Then `asyncio.run(main())` starts the test application.

However, in a Jupyter notebook, an event loop is generally already running.

If you are practicing the functions directly inside a notebook, use:

```python
await main()
```

Instead of:

```python
asyncio.run(main())
```

This helps avoid the common error:

```text
RuntimeError: asyncio.run() cannot be called
from a running event loop
```

## 3.12. Expected terminal output

Assuming the packages are installed, the filenames are correct, and the connection succeeds, the output may resemble:

```text
Connected to MCP Server.

Available Tools
----------------
current_time
roll_dice
generate_password

Dice Result: 4
```

The dice result will vary.

## 3.13. Why this file is important

Imagine your complete AI application fails.

There could be several possible causes: the MCP server, the MCP client, model configuration, prompts, or LLM response parsing.

By running `test_client.py` independently, you can verify the MCP portion without making any LLM calls.

That is a fundamental software engineering practice called **component isolation**.

---

# Phase 4 — AI Agent (`agent.py`)

**Difficulty:** Intermediate

**Learning objective:** Understand how to build an AI agent using an LLM, dynamic tool discovery, planning, tool execution, and natural-language response generation.

This is the most important file from the Agentic AI learning perspective.

Unlike `test_client.py`, where you manually select the tool, `agent.py` allows an LLM to decide which tool should be executed based on the user's request.

## 4.1. Functions in agent.py

| Function | Responsibility |
|---|---|
| `build_tool_descriptions()` | Converts MCP tool definitions into readable text |
| `planner()` | Uses the LLM to select an appropriate tool |
| `generate_response()` | Uses the LLM to convert the tool result into a natural-language answer |
| `main()` | Coordinates the complete application |

The file combines all the previous components into a single workflow. (Source: `agent(4).py`, lines 1–178.)

## 4.2. Understanding the complete agentic workflow

```text
User Request
"Please roll a dice for me"
        ↓
Tool Discovery
Retrieve available MCP tools
        ↓
Build Tool Descriptions
Convert tool metadata into prompt text
        ↓
LLM Call 1 — Planner
Select roll_dice
        ↓
MCP Tool Execution
Execute roll_dice()
        ↓
Observation
Receive result: 4
        ↓
LLM Call 2 — Response Generation
Transform the result into an answer
        ↓
Final Response
"You rolled a 4!"
```

Notice that your project makes two separate LLM calls for every successful user request.

The first call is for decision-making, and the second call is for response generation.

## 4.3. Importing required packages

```python
import asyncio

from openai import OpenAI
from dotenv import load_dotenv
import os
```

### asyncio

```python
import asyncio
```

Manages the asynchronous execution of the main application.

You already learned this in `test_client.py`.

### OpenAI

```python
from openai import OpenAI
```

Imports the `OpenAI` client class from the OpenAI Python SDK.

Your project uses this class to communicate with an OpenAI-compatible API.

An important distinction is that using the OpenAI SDK does not necessarily mean that you are using an OpenAI model.

Depending on the configured endpoint, compatible APIs can include Ollama and other model providers.

### dotenv

```python
from dotenv import load_dotenv
```

Imports the `load_dotenv()` function from the `python-dotenv` package.

Its purpose is to load configuration values from a `.env` file.

### os

```python
import os
```

`os` is a built-in Python module used to interact with operating-system functionality.

Your project specifically uses:

```python
os.getenv()
```

To retrieve environment variables.

## 4.4. Loading environment variables

```python
# Load configuration
load_dotenv()
```

The first line is a Python comment.

Python does not execute comments. They are written to explain the code to developers.

The second line loads environment variables from a `.env` file when one is found.

A possible configuration for local Ollama is:

```env
BASE_URL=http://localhost:11434/v1
API_KEY=ollama
MODEL=your-installed-model-name
```

This is an illustrative configuration, not a copy of your actual `.env` file, because you did not upload that file.

Replace the model name with an actual installed model.

### How load_dotenv() works

```text
.env file
BASE_URL = API endpoint
API_KEY = API credential
MODEL = Model name
        ↓
load_dotenv()
        ↓
Environment variables
        ↓
os.getenv("MODEL")
Retrieves the configured model name
```

Using a `.env` file prevents you from needing to hardcode configuration and credentials inside the Python source code.

## 4.5. Creating the LLM client

```python
# Create AI client
client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)
```

### Understanding os.getenv()

```python
os.getenv("BASE_URL")
```

Retrieves the environment variable named `BASE_URL`.

Similarly:

```python
os.getenv("API_KEY")
```

Retrieves the environment variable named `API_KEY`.

If the requested environment variable is missing, `os.getenv()` returns `None` unless a different default is supplied.

### Understanding the OpenAI constructor

```python
OpenAI(
    base_url=...,
    api_key=...
)
```

This creates the SDK client object.

| Parameter | Purpose |
|---|---|
| `base_url` | API endpoint where requests are sent |
| `api_key` | Credential or configured key value |

```python
client = OpenAI(...)
```

Stores the LLM client object in the global variable `client`.

This object will later be used by both the planner and the response generation function.

### Important distinction — two different clients

There are two different types of clients in your project.

| LLM Client | MCP Client |
|---|---|
| `OpenAI(...)` | `Client("server.py")` |
| Communicates with | Communicates with |
| **AI model API** | **MCP server** |
| Responsibilities | Responsibilities |
| Tool selection and answer generation. | Tool discovery and execution. |

Do not confuse these two clients.

Your project uses the same variable name, `client`, for both in different scopes. This works in the current code, but can be confusing for a beginner.

## 4.6. Importing MCP helper functions

```python
from mcp_client import (
    connect,
    disconnect,
    discover_tools,
    execute_tool
)
```

This imports the four functions that you learned in Phase 2.

The AI agent does not need to implement MCP communication again. It simply imports the reusable functions.

This demonstrates an important software engineering principle called **code reusability**.

---

## 4.7. First agent function — build_tool_descriptions()

Original code:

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

### Purpose of this function

The MCP server returns tool objects.

However, your planner needs readable tool information that can be inserted into a text prompt.

This function converts the tool objects into a single formatted string.

### Line-by-line explanation

```python
def build_tool_descriptions(tools):
```

Defines a regular Python function that receives a list of MCP tool objects.

It is not asynchronous because it performs ordinary string processing and does not need to await anything.

```python
descriptions = ""
```

Creates an empty string.

This variable will accumulate all the tool descriptions.

```python
for tool in tools:
```

Iterates over each tool object in the list.

If there are three tools, the loop executes three times.

```python
descriptions += f"""
```

The `+=` operator adds a new string to the existing string.

For example:

```python
message = ""

message += "Hello "

message += "World"

print(message)
```

Output:

```text
Hello World
```

In your project, the same principle is used to accumulate tool descriptions.

### Understanding f-strings

```python
f"""
Tool:
{tool.name}

Description:
{tool.description}
"""
```

An f-string allows Python variables and expressions to be inserted directly inside a string.

Example:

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

The triple quotes allow the string to span multiple lines.

### Understanding tool.name and tool.description

```python
tool.name
```

Retrieves the tool name.

```python
tool.description
```

Retrieves the tool description.

Remember the original server code:

```python
@mcp.tool()
def roll_dice():

    """Roll a six-sided dice."""

    return random.randint(1,6)
```

The function name and docstring provide information that is exposed through MCP tool discovery.

### Understanding the loop execution

**String accumulation simulator**

| Iteration | Current value of descriptions |
|---|---|
| Start — 0/3 | `""` — Empty string |
| 1/3 | Tool: current_time; Description: Return the current date and time. |
| 2/3 | Tool: current_time; Description: Return the current date and time. / Tool: roll_dice; Description: Roll a six-sided dice. |
| 3/3 | Tool: current_time; Description: Return the current date and time. / Tool: roll_dice; Description: Roll a six-sided dice. / Tool: generate_password; Description: Generate a secure password. |

The string grows after each iteration.

Finally:

```python
return descriptions
```

Returns the complete string containing all available tool names and descriptions.

### Why is this function so important?

An LLM cannot automatically understand an arbitrary Python object stored in your program's memory.

Your application must provide the relevant information to the model.

In this project, that information is supplied through a dynamically constructed text prompt.

This is a manual form of tool representation for the LLM.

---

## 4.8. Second agent function — planner()

This is the decision-making component of your AI agent.

Original code:

```python
def planner(user_request, tools):

    tool_descriptions = build_tool_descriptions(
        tools
    )

    prompt = f"""
You are an AI Planner.

Available Tools

{tool_descriptions}

Instructions

1. Select the best tool.
2. Reply ONLY with the tool name.
3. Do not explain.

User Request

{user_request}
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

    tool_name = response.choices[0].message.content

    return tool_name.strip()
```

### Understanding the function parameters

```python
def planner(user_request, tools):
```

The function receives two inputs.

| Parameter | Example |
|---|---|
| `user_request` | `"What is the current time?"` |
| `tools` | List of available MCP tool objects |

The purpose of the planner is to return the name of the most appropriate tool.

### Creating the tool descriptions

```python
tool_descriptions = build_tool_descriptions(
    tools
)
```

Calls the previous helper function and stores its returned string inside `tool_descriptions`.

### Creating the dynamic prompt

```python
prompt = f"""
You are an AI Planner.

Available Tools

{tool_descriptions}
...
User Request

{user_request}
"""
```

The prompt contains three essential components.

| Prompt component | Purpose |
|---|---|
| Role instruction | Tell the model to act as a planner |
| Available tools | Describe the possible actions |
| User request | Explain the user's desired task |

### Understanding what the LLM receives

Suppose the user enters:

```text
Please roll a dice for me.
```

The constructed prompt will resemble:

```text
You are an AI Planner.

Available Tools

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

Instructions

1. Select the best tool.
2. Reply ONLY with the tool name.
3. Do not explain.

User Request

Please roll a dice for me.
```

The expected LLM response is:

```text
roll_dice
```

Notice that the model does not roll the dice.

It only determines which function should be executed.

### Interactive planner demonstration

Choose a user request

| User request | Appropriate planner selection | Explanation |
|---|---|---|
| What is the current time? | `current_time` | The user is requesting live date and time information. |
| Roll a dice for me. | `roll_dice` | The user is requesting a random dice result. |
| Generate a secure password. | `generate_password` | The user is requesting password generation. |
| Generate a 20-character password. | `generate_password` | The tool is appropriate, but the current planner cannot return the requested length argument. |
| What is the capital of France? | No suitable tool | None of the three tools can answer this question. The original prompt does not provide a proper no-tool option. |

Teaching simulation of expected tool selection, not a live LLM response.

### Understanding the LLM API call

```python
response = client.chat.completions.create(
```

This sends a chat completion request to the configured model API.

Breaking down the object structure:

```text
client
  │
  └── chat
       │
       └── completions
            │
            └── create()
```

The `client` here is the global OpenAI SDK client created earlier.

### Model configuration

```python
model=os.getenv("MODEL"),
```

Retrieves the model name from the environment.

This makes it possible to change the model through configuration without modifying the planner function.

### Understanding messages

```python
messages=[
    {
        "role": "user",
        "content": prompt
    }
]
```

The `messages` parameter contains a list.

Inside that list is a dictionary with two keys.

| Dictionary key | Meaning |
|---|---|
| `role` | Identifies the message role |
| `content` | Contains the message text |

In the original code, all planner instructions and user input are combined into one message with the `user` role.

An improvement would be to separate planner instructions from the user's request using appropriate message roles.

### Understanding the response object

```python
tool_name = response.choices[0].message.content
```

This expression looks complicated, but it is similar to the `result.content[0].text` expression from `test_client.py`.

```text
response
Complete API response object
        ↓
response.choices
List of model-generated choices
        ↓
response.choices[0]
First generated choice
        ↓
response.choices[0].message
Message object from that choice
        ↓
response.choices[0].message.content
Generated text: "roll_dice"
```

The final value is stored in:

```python
tool_name
```

### Understanding strip()

```python
return tool_name.strip()
```

The `strip()` method removes leading and trailing whitespace from a string.

Example:

```python
tool_name = "  roll_dice  "

print(tool_name.strip())
```

Output:

```text
roll_dice
```

Another example:

```python
tool_name = "\nroll_dice\n"

print(tool_name.strip())
```

Output:

```text
roll_dice
```

This is useful because an LLM may return unnecessary whitespace or line breaks.

However, `strip()` does not validate that the returned tool actually exists. It also does not remove all possible unwanted formatting, such as Markdown code fences.

### Final understanding of planner()

```text
User request
      +
Available tool descriptions
      │
      ▼
Construct prompt
      │
      ▼
Send prompt to LLM
      │
      ▼
Extract LLM response
      │
      ▼
Return selected tool name
```

---

## 4.9. Third agent function — generate_response()

Original code:

```python
def generate_response(user_request, tool_result):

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

    response = client.chat.completions.create(

        model=os.getenv("MODEL"),

        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content
```

### Understanding the function parameters

```python
def generate_response(user_request, tool_result):
```

The function receives the original question and the result returned by the MCP tool.

Example:

```python
user_request = "Roll a dice for me."
```

The tool result contains the generated number, for example, 4.

The objective is to transform the raw result into a human-friendly answer.

### Understanding the prompt

```python
prompt = f"""
The user asked:

{user_request}

The tool returned:

{tool_result}
...
"""
```

The prompt dynamically combines the original user request with the tool execution result.

Conceptually:

```text
The user asked:

Roll a dice for me.

The tool returned:

4

Respond directly to the user in a natural,
conversational way.
```

Expected model response:

```text
You rolled a 4!
```

In the actual uploaded code, `tool_result` is an MCP result object, so the prompt may contain its string representation rather than just the value `4`.

### Understanding factual grounding

```text
Use the tool result as the factual source.
```

This instruction tells the model that the answer should be based on the information returned by the tool.

This is conceptually related to what you learn in RAG.

| RAG | MCP tool-based agent |
|---|---|
| Retrieves relevant document information | Executes an external tool |
| Inserts retrieved context into the prompt | Inserts tool output into the prompt |
| Generates an answer using retrieved context | Generates an answer using tool output |

Both architectures supply external information to the LLM before response generation.

However, your current project is not a RAG application because it does not retrieve information from a document collection or retrieval system.

### Understanding the remaining instructions

| Instruction | Purpose |
|---|---|
| Transform raw tool output | Make the result easier to understand |
| Do not simply copy raw values | Encourage conversational responses |
| Do not add unnecessary information | Reduce irrelevant generated content |
| Do not mention internal processing | Present a user-facing answer |
| Keep the response concise | Avoid unnecessary explanation |

These instructions guide the model, but do not guarantee that it will always follow them.

### Second LLM API call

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

This uses the same SDK client and model configuration as the planner.

The difference is the prompt and the expected output.

| First LLM call | Second LLM call |
|---|---|
| `planner()` | `generate_response()` |
| Selects a tool | Generates a response |
| Receives available tools | Receives tool result |
| Returns a tool name | Returns natural-language text |

Finally:

```python
return response.choices[0].message.content
```

Extracts and returns the generated answer.

---

## 4.10. Fourth agent function — main()

This function is the orchestrator of the entire AI application.

Original code:

```python
async def main():

    client = await connect()

    tools = await discover_tools(
        client
    )

    print()
    print("Available Tools")
    print("----------------")

    for tool in tools:
        print(tool.name)

    print()

    user_request = input(
        "User : "
    )

    tool_name = planner(
        user_request,
        tools
    )

    print()

    print(
        "Planner Selected:",
        tool_name
    )

    tool_result = await execute_tool(
        client,
        tool_name
    )

    final_answer = generate_response(
        user_request,
        tool_result
    )

    print()

    print(final_answer)

    await disconnect(
        client
    )


if __name__ == "__main__":

    asyncio.run(main())
```

### Step 1 — Define the asynchronous main function

```python
async def main():
```

Defines the main asynchronous function because it needs to await MCP operations.

### Step 2 — Connect to the MCP server

```python
client = await connect()
```

Opens the MCP connection and stores the connected MCP client.

### Understanding local and global variables

Earlier in `agent.py`, you created:

```python
client = OpenAI(...)
```

Now inside `main()`:

```python
client = await connect()
```

Why does this not overwrite the global OpenAI client?

Because Python functions have their own local scope.

```text
Global scope — agent.py
│
├── client = OpenAI(...)
│   LLM client used by planner() and generate_response()
│
└── Local scope — main()
    │
    └── client = await connect()
        MCP client used for tool discovery and execution
```

Two variables with the same name exist in different scopes.

Although this is valid Python, I would recommend more descriptive variable names in future projects:

```python
llm_client = OpenAI(...)
```

And:

```python
mcp_client = await connect()
```

That makes the separation easier to understand.

### Step 3 — Discover the available tools

```python
tools = await discover_tools(
    client
)
```

Retrieves the list of MCP tool objects.

### Step 4 — Display the available tools

```python
print()
print("Available Tools")
print("----------------")

for tool in tools:
    print(tool.name)

print()
```

The loop displays the discovered tool names in the terminal.

Expected output:

```text
Available Tools
----------------
current_time
roll_dice
generate_password
```

### Step 5 — Receive the user request

```python
user_request = input(
    "User : "
)
```

The built-in `input()` function pauses execution and waits for the user to enter text.

For example:

```text
User : Roll a dice for me.
```

After the user presses Enter:

```python
user_request = "Roll a dice for me."
```

The value is stored as a string.

### Step 6 — Call the AI planner

```python
tool_name = planner(
    user_request,
    tools
)
```

The function receives:

```python
user_request
```

And:

```python
tools
```

It creates the prompt, sends it to the LLM, and extracts the selected tool name.

Possible returned value:

```python
tool_name = "roll_dice"
```

Notice that `planner()` is called without `await`.

That is because it is defined using:

```python
def planner(...)
```

Rather than:

```python
async def planner(...)
```

Its OpenAI SDK request is synchronous and therefore blocks the asynchronous event loop while that request is being processed. This is acceptable for a simple sequential teaching application, but it is a limitation for concurrent applications.

### Step 7 — Print the planner decision

```python
print(
    "Planner Selected:",
    tool_name
)
```

Example output:

```text
Planner Selected: roll_dice
```

This helps the developer see whether the LLM selected the correct tool.

### Step 8 — Execute the selected tool

```python
tool_result = await execute_tool(
    client,
    tool_name
)
```

Now the MCP client sends the tool execution request.

If:

```python
tool_name = "roll_dice"
```

Then the effective operation is:

```python
await execute_tool(
    client,
    "roll_dice"
)
```

The result is returned from the server and stored in `tool_result`.

### Step 9 — Generate the final answer

```python
final_answer = generate_response(
    user_request,
    tool_result
)
```

The original user request and the tool result are passed to the second LLM function.

Example response:

```python
final_answer = "You rolled a 4!"
```

### Step 10 — Display the final answer

```python
print()

print(final_answer)
```

Displays the natural-language response in the terminal.

### Step 11 — Disconnect

```python
await disconnect(
    client
)
```

Closes the MCP connection.

### Step 12 — Start the application

```python
if __name__ == "__main__":

    asyncio.run(main())
```

Starts the asynchronous main function when `agent.py` is executed directly.

---

# 5. Complete execution simulation

Suppose the user enters:

```text
Roll a dice for me.
```

**Execution debugger**

| Step | Currently executing file | Function | Description | Operation or returned value |
|---:|---|---|---|---|
| 1 | `agent.py` | `main()` | Start the application. | `asyncio.run(main())` |
| 2 | `mcp_client.py` | `connect()` | Open the connection to the MCP server. | `Client("server.py")` |
| 3 | `mcp_client.py` | `discover_tools()` | Retrieve three available tools. | current_time, roll_dice, generate_password |
| 4 | `agent.py` | `input()` | Receive the user's question. | "Roll a dice for me." |
| 5 | `agent.py` | `build_tool_descriptions()` | Convert tool objects into prompt text. | Names + descriptions |
| 6 | `agent.py` | `planner()` | First LLM call selects a tool. | `tool_name = "roll_dice"` |
| 7 | `mcp_client.py` | `execute_tool()` | Send a tool call request. | `call_tool("roll_dice", {})` |
| 8 | `server.py` | `roll_dice()` | Execute the actual Python function. | `random.randint(1, 6) → 4` |
| 9 | `agent.py` | `generate_response()` | Second LLM call generates the answer. | "You rolled a 4!" |
| 10 | `agent.py` | `print()` | Display the answer to the user. | You rolled a 4! |
| 11 | `mcp_client.py` | `disconnect()` | Close the connection. | Application complete |

**Execution history**

```text
main() — agent.py
    ↓
connect() — mcp_client.py
    ↓
discover_tools() — mcp_client.py
    ↓
input() — agent.py
    ↓
build_tool_descriptions() — agent.py
    ↓
planner() — agent.py
    ↓
execute_tool() — mcp_client.py
    ↓
roll_dice() — server.py
    ↓
generate_response() — agent.py
    ↓
print() — agent.py
    ↓
disconnect() — mcp_client.py
```

Use the Next step button to understand how program control moves from one Python file to another.

---

# 6. Difference between test_client.py and agent.py

| Feature | `test_client.py` | `agent.py` |
|---|---|---|
| Connect to MCP server | Yes | Yes |
| Discover tools dynamically | Yes | Yes |
| Execute MCP tools | Yes | Yes |
| Uses an LLM | No | Yes |
| Tool selection | Hardcoded | LLM-based |
| User input | No | Yes |
| Natural-language generation | No | Yes |
| Planning | No | Yes |
| MCP testing | Yes | Yes, as part of the workflow |

### Test client approach

```python
result = await execute_tool(
    client,
    "roll_dice"
)
```

The developer determines which tool to execute.

### AI agent approach

```python
tool_name = planner(
    user_request,
    tools
)

tool_result = await execute_tool(
    client,
    tool_name
)
```

The LLM determines which tool should be executed.

This is the fundamental transition from a traditional tool-calling application to an AI-driven tool selection workflow.

---

# 7. Relationship with Agentic AI concepts

Your project implements several foundational Agentic AI concepts without using an agent framework.

```text
                   User Goal
                       ↓
Plan              Act                Observe
Select tool  →    Execute tool  →    Read result
                                         │
                   ┌─────────────────────┘
                   ▼
                 Respond
            Generate final answer
```

| Agentic AI concept | Implementation in your project |
|---|---|
| User goal | `user_request` |
| Tool discovery | `discover_tools()` |
| Tool representation | `build_tool_descriptions()` |
| Planning | `planner()` |
| Decision-making | LLM-selected tool name |
| Action | `execute_tool()` |
| Observation | `tool_result` |
| Response | `generate_response()` |
| Orchestration | `main()` |

Your project is a **single-step, LLM-driven tool-using agent**.

It contains a plan-action-observation-response workflow, but it is not yet a complete iterative ReAct agent.

A more advanced agent can repeatedly select tools, evaluate results, change its plan, and continue until the user's goal is achieved.

Your current project executes only one tool per request.

---

# 8. Important limitations and improvements in the uploaded code

I have identified several limitations that are worth understanding as part of your learning journey. These are based on static analysis of the uploaded code; I have not executed the complete MCP and LLM application.

## 8.1. Tool arguments are not generated by the planner

This is the most important functional limitation.

The server supports:

```python
def generate_password(length: int = 12):
```

The MCP client also supports:

```python
async def execute_tool(
    client,
    tool_name,
    arguments=None
):
```

But the planner only returns:

```text
generate_password
```

And the main function calls:

```python
tool_result = await execute_tool(
    client,
    tool_name
)
```

It does not supply the length.

Suppose the user asks:

```text
Generate a password with 20 characters.
```

The following happens:

```text
User request
Generate a 20-character password
        ↓
Planner output
generate_password
        ↓
MCP arguments
{}
Requested length was not passed
        ↓
Server execution
generate_password(length=12)
12 characters
Instead of the requested 20 characters
```

The solution is to make the planner return structured information such as:

```json
{
    "tool_name": "generate_password",
    "arguments": {
        "length": 20
    }
}
```

Then validate and pass both values to the execution function.

This would be an excellent next project improvement.

## 8.2. The planner does not validate the tool name

The model may return an invalid tool name.

For example:

```text
get_current_time
```

But the actual tool is:

```text
current_time
```

You can introduce a list comprehension to validate the model's decision.

```python
available_tools = [
    tool.name
    for tool in tools
]
```

This produces:

```python
[
    "current_time",
    "roll_dice",
    "generate_password"
]
```

Then validate:

```python
if tool_name not in available_tools:

    print("Invalid tool selected.")

    return
```

This is an additional Python logic exercise involving lists, list comprehension, conditions, and membership operators.

## 8.3. There is no option for an unsupported request

Suppose the user asks:

```text
What is machine learning?
```

None of the available tools is relevant.

However, the planner instruction says:

```text
Select the best tool.
```

There is no explicit option to select no tool.

A better planner should be able to return something such as:

```json
{
    "tool_name": null,
    "arguments": {}
}
```

The application can then generate an appropriate direct response or explain that the request is unsupported.

## 8.4. The connection may not close if an error occurs

The current workflow closes the connection only after successful execution reaches:

```python
await disconnect(client)
```

If an exception occurs before this line, the cleanup operation may not execute.

A useful improvement is:

```python
async def main():

    client = await connect()

    try:

        tools = await discover_tools(client)

        result = await execute_tool(
            client,
            "roll_dice"
        )

        print(result.content[0].text)

    finally:

        await disconnect(client)
```

The `finally` block executes when Python leaves the `try` block, including when an exception is raised.

For this example, the connection must first have been established successfully.

An asynchronous context manager is another useful approach.

## 8.5. The tool result should be extracted more carefully

In `test_client.py`, you correctly extract the text result:

```python
result.content[0].text
```

But in `agent.py`, the complete result object is inserted into the prompt:

```python
{tool_result}
```

For the expected text-based tools in this project, a simple improvement is:

```python
tool_text = tool_result.content[0].text

final_answer = generate_response(
    user_request,
    tool_text
)
```

For a more general MCP application, you would check the result's content type and handle structured or error results as well.

## 8.6. The password tool needs validation and security improvements

The password tool accepts a length but does not validate whether that length is reasonable.

For example:

```python
generate_password(0)
```

Returns an empty string.

Also, selecting randomly from a combined character pool does not guarantee that every generated password contains uppercase letters, lowercase letters, digits, and punctuation.

Most importantly, the agent sends the generated password to the configured LLM endpoint for response generation. Actual passwords should not be sent to an external model service unnecessarily.

For real password generation, return the secret directly to the user through an appropriate secure interface instead of passing it into another LLM prompt.

## 8.7. The application processes only one request

The main function calls `input()` only once.

Therefore, after generating the answer, the application disconnects and terminates.

You can eventually improve it using a `while` loop:

```python
while True:

    user_request = input("User: ")

    if user_request.lower() == "exit":
        break

    print("Processing:", user_request)
```

This introduces a conversational loop.

However, adding a loop alone does not create conversation memory. You would need to store and supply relevant conversation history separately.

---

# 9. Recommended project setup using UV

Since you are working with Python 3.12 and UV for your newer projects, you can use the following setup.

## Step 1 — Create a project

```powershell
mkdir mcp-ai-agent

cd mcp-ai-agent

uv init --python 3.12
```

## Step 2 — Install the required packages

```powershell
uv add fastmcp openai python-dotenv
```

The following modules are part of Python's standard library, so you do not need to install them separately.

| Module | Installation needed? |
|---|---|
| `asyncio` | No |
| `datetime` | No |
| `os` | No |
| `random` | No |
| `secrets` | No |
| `string` | No |
| `fastmcp` | Yes |
| `openai` | Yes |
| `dotenv` | Yes, via `python-dotenv` |

## Step 3 — Place the Python files inside the project

```text
mcp-ai-agent/
├── .venv/
├── .env
├── .gitignore
├── .python-version
├── agent.py
├── mcp_client.py
├── server.py
├── test_client.py
├── pyproject.toml
└── uv.lock
```

Add this entry to your `.gitignore` file:

```gitignore
.env
.venv/
__pycache__/
```

## Step 4 — Test MCP communication independently

```powershell
uv run python test_client.py
```

This should be your first execution.

With the local server-script client configuration, you generally do not need to start a separate MCP server terminal manually.

## Step 5 — Configure your model

If you are using Ollama as indicated by the comments in your uploaded code, configure a valid local endpoint and installed model in your `.env` file.

```env
BASE_URL=http://localhost:11434/v1
API_KEY=ollama
MODEL=your-installed-model-name
```

You can check your locally installed Ollama models with:

```powershell
ollama list
```

Ensure Ollama is running before executing the agent.

## Step 6 — Execute the complete AI agent

```powershell
uv run python agent.py
```

An illustrative successful execution would be:

```text
Connected to MCP Server.

Available Tools
----------------
current_time
roll_dice
generate_password

User : Roll a dice for me.

Planner Selected: roll_dice

You rolled a 4!
```

---

# 10. Recommended Python practice exercises

Before moving towards advanced MCP projects, I recommend that you implement a few additional tools yourself.

## Exercise 1 — Addition tool

```python
@mcp.tool()
def add_numbers(a: int, b: int):
    """Add two numbers."""

    return a + b
```

Test it manually:

```python
result = await execute_tool(
    client,
    "add_numbers",
    {
        "a": 10,
        "b": 20
    }
)

print(result.content[0].text)
```

Expected result:

```text
30
```

**Learning concepts:** Function parameters, dictionaries, arithmetic operators, MCP tool input schemas.

## Exercise 2 — Even or odd tool

```python
@mcp.tool()
def check_number(number: int):
    """Check whether a number is even or odd."""

    if number % 2 == 0:

        return "Even"

    else:

        return "Odd"
```

Test:

```python
result = await execute_tool(
    client,
    "check_number",
    {"number": 7}
)
```

Expected result:

```text
Odd
```

**Learning concepts:** Conditions, modulo operator, return statements.

## Exercise 3 — Generate multiple dice results

```python
@mcp.tool()
def roll_multiple_dice(count: int = 3):
    """Roll a dice multiple times."""

    results = []

    for _ in range(count):

        number = random.randint(1, 6)

        results.append(number)

    return results
```

Possible output:

```python
[4, 2, 6]
```

**Learning concepts:** Loops, lists, append(), default parameters.

## Exercise 4 — Filter even numbers

```python
@mcp.tool()
def filter_even_numbers(numbers: list[int]):
    """Return only even numbers from a list."""

    result = [
        number
        for number in numbers
        if number % 2 == 0
    ]

    return result
```

Test input:

```python
{
    "numbers": [1, 2, 3, 4, 5, 6]
}
```

Expected result:

```python
[2, 4, 6]
```

**Learning concepts:** List comprehension, conditions, type hints, list-based MCP arguments.

All these parameterized tools can be tested directly through `execute_tool()`. Your current AI planner would need the structured argument-generation improvement before it could execute them correctly based on natural-language requests.

---

# 11. My assessment of this project from a learning perspective

**Educational value**

My subjective assessment of the uploaded implementation, not benchmark results.

| Category | Score |
|---|---:|
| Python fundamentals | 8.5/10 |
| MCP fundamentals | 9/10 |
| Asynchronous programming | 8/10 |
| Prompt engineering | 8/10 |
| Agentic AI fundamentals | 8.5/10 |
| Advanced agent orchestration | 4/10 |
| Production readiness | 3/10 |
| Current resume project value | 5/10 |

**Overall learning value:** 9/10

Especially suitable for learning MCP before using agent frameworks.

The most valuable aspect of this project is that you are building the tool-selection and execution workflow yourself, rather than relying on a framework to hide the underlying logic.

When you later use LangChain or LangGraph, you will have a much better understanding of what those frameworks are doing internally.

# 12. Recommended continuation roadmap

I would recommend gradually extending this project rather than immediately replacing it with a LangGraph implementation.

| Phase | Learning objective | Difficulty |
|---|---|---|
| 1 | Understand MCP server and tool decorators | Beginner |
| 2 | Understand MCP client and asynchronous programming | Beginner |
| 3 | Test tool discovery and execution independently | Beginner |
| 4 | Understand LLM planning and response generation | Intermediate |
| 5 | Implement structured planner output with Pydantic | Intermediate |
| 6 | Implement dynamic tool argument generation | Intermediate |
| 7 | Add validation, error handling and logging | Intermediate |
| 8 | Implement multiple tool calls and conversation history | Intermediate |
| 9 | Integrate a RAG-based MCP tool | Advanced |
| 10 | Integrate MCP with LangGraph | Advanced |
| 11 | Expose the agent through a FastAPI backend | Advanced |
| 12 | Add evaluation, tracing, security and deployment | Advanced |

## Future project architecture

```text
                   User / Frontend
                    Chat interface
                           ↓
                        FastAPI
           API endpoints and Pydantic validation
                           ↓
                    LangGraph Agent
          Planning, state and conditional routing
                           ↓
                      MCP Client
              Tool discovery and execution
                           │
            ┌──────────────┼──────────────┐
            ▼              ▼              ▼
       Utility MCP      RAG MCP      Database MCP
       Python tools   Retrieval tools  Data tools
                           │
                           ▼
                    Vector database
```

Proposed future architecture, not the current uploaded implementation.

This progression would eventually combine your major learning areas: Python, Pydantic, FastAPI, MCP, RAG, LangChain, and LangGraph into one practical end-to-end application.

---

# 13. Self-assessment checklist

Before proceeding to advanced improvements, make sure you can explain the following concepts without copying the code.

**Learning progress**

0 of 16 concepts understood — 0%

- [ ] I understand how FastMCP creates an MCP server.
- [ ] I understand how @mcp.tool() registers a Python function.
- [ ] I understand the purpose of docstrings and type hints.
- [ ] I understand random, secrets, range(), and join().
- [ ] I understand async, await, and asyncio.run().
- [ ] I understand how the MCP client connects and disconnects.
- [ ] I understand dynamic tool discovery.
- [ ] I understand how tool names and arguments are passed.
- [ ] I understand result.content[0].text.
- [ ] I understand f-strings and string accumulation.
- [ ] I understand how the planner selects a tool.
- [ ] I understand response.choices[0].message.content.
- [ ] I understand why the project makes two LLM calls.
- [ ] I understand local and global variable scope.
- [ ] I understand the limitations of the current AI agent.
- [ ] I can create and test a new MCP tool independently.

**My recommendation:** Master these four original files before introducing LangChain or LangGraph. Your next practical milestone should be to modify the planner so it can return both a tool name and its arguments using a Pydantic schema. That improvement will teach you structured LLM outputs, dynamic tool calling, input validation, and the foundations of more advanced Agentic AI systems.
