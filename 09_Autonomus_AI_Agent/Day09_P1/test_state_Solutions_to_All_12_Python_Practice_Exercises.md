# `test_state.py` — Solutions to All 12 Python Practice Exercises

Now that we have understood both `state.py` and `test_state.py`, our next goal is to strengthen your Python programming logic while learning how an AI agent manages its execution state.

We will continue using the original six functions from `state.py`. We will not introduce LangChain, LangGraph, or external libraries at this stage. Our objective is to understand the core Python logic behind Agentic AI before using advanced frameworks.

For every exercise, we will cover:

- Objective of the exercise.
- Complete runnable Python code.
- Expected output.
- Beginner-friendly line-by-line explanation.
- Internal execution process.
- Relevant Agentic AI concept.

All the examples are designed to be executed in your Jupyter Notebook using Python 3.12.

---

## Learning roadmap

| Exercise | Topic | Python concept | Agentic AI concept |
|---|---|---|---|
| 1 | State initialization | Functions and arguments | Initial state |
| 2 | Dictionary access | Keys and values | Accessing agent information |
| 3 | Action tracking | Lists and `append()` | Action history |
| 4 | Observation tracking | Nested dictionaries | Tool results |
| 5 | Step management | Increment operators | Execution iterations |
| 6 | Nested dictionary access | List indexing | Retrieving past observations |
| 7 | Iterating over observations | `for` loop | Execution history |
| 8 | Extracting observation values | List comprehension | Result extraction |
| 9 | Combining observations | String `join()` | Final answer generation |
| 10 | Execution conditions | Boolean logic | Agent termination |
| 11 | Repeated execution | `while` loop | Agent execution loop |
| 12 | Automated testing | Assertions | State verification |

---

# Phase 1 — Preparing your Jupyter Notebook

## 1. Recommended folder structure

Create the following folder structure:

```text
agent_state_learning/
│
├── state.py
├── test_state.py
│
└── state_practice_exercises.ipynb
```

| File | Responsibility |
|---|---|
| `state.py` | Contains reusable state management functions |
| `test_state.py` | Contains your original demonstration script |
| `state_practice_exercises.ipynb` | Contains solutions to all 12 practice exercises |

The notebook and `state.py` should be in the same directory for the following imports to work normally.

## 2. Original code of `state.py`

Keep your original `state.py` unchanged.

```python
def create_state(user_request, max_steps=5):
    return {
        "user_request": user_request,
        "current_step": 0,
        "max_steps": max_steps,
        "actions": [],
        "observations": [],
        "finished": False,
        "final_answer": ""
    }


def add_action(state, action):
    state["actions"].append(action)


def record_observation(state, action, observation):
    state["observations"].append(
        {
            "step": state["current_step"],
            "action": action,
            "observation": observation
        }
    )


def next_step(state):
    state["current_step"] += 1


def can_continue(state):
    return (
        not state["finished"]
        and state["current_step"] < state["max_steps"]
    )


def finish(state, answer):
    state["final_answer"] = answer
    state["finished"] = True
```

These are the original six functions that we studied previously.

## 3. Jupyter Notebook — Cell 1: Importing the functions

```python
from state import (
    create_state,
    add_action,
    record_observation,
    next_step,
    can_continue,
    finish
)

from pprint import pprint
```

### Explanation

```python
from state import (
```

This tells Python to import specific functions from the `state.py` module.

Instead of using:

```python
from state import *
```

we are explicitly importing all six functions so that you can clearly see which functions are available in the notebook.

```python
from pprint import pprint
```

This imports the built-in `pprint()` function, which displays nested dictionaries and lists in a more readable format.

You do not need to install any additional Python packages for these exercises.

**Important notebook instruction:** Execute the import cell first. Every exercise below creates its own fresh state so that you can practice each exercise independently without accidentally carrying over values from previous exercises.

---

# Phase 2 — State initialization and basic Python logic

## Exercise 1 — State initialization

### Objective

Create a state with a user request of your choice and set `max_steps=10`.

We will use a RAG-related user request for this exercise.

### Jupyter Notebook — Cell 2

```python
state = create_state(
    user_request="Explain how RAG works.",
    max_steps=10
)

pprint(state, sort_dicts=False)
```

### Expected output

```python
{'user_request': 'Explain how RAG works.',
 'current_step': 0,
 'max_steps': 10,
 'actions': [],
 'observations': [],
 'finished': False,
 'final_answer': ''}
```

### Line-by-line explanation

#### Line 1

```python
state = create_state(
```

We are calling the `create_state()` function imported from `state.py`.

This function returns a dictionary.

The assignment operator `=` stores the returned dictionary inside the variable named `state`.

#### Line 2

```python
user_request="Explain how RAG works.",
```

We are passing a string as a keyword argument.

The parameter name is:

```python
user_request
```

The argument value is:

```python
"Explain how RAG works."
```

Internally, the function receives this string and stores it inside the dictionary under the `"user_request"` key.

#### Line 3

```python
max_steps=10
```

Recall that our original function contains:

```python
def create_state(user_request, max_steps=5):
```

The default value of `max_steps` is five.

However, we are explicitly passing ten.

Therefore, Python uses:

```python
max_steps = 10
```

instead of the default value.

#### Line 4

```python
)
```

This closes the function call.

#### Line 5

```python
pprint(state, sort_dicts=False)
```

This displays the complete state dictionary.

The argument:

```python
sort_dicts=False
```

tells `pprint()` to preserve the original insertion order of the dictionary keys instead of sorting them alphabetically.

### Internal execution process

```text
create_state(
    user_request="Explain how RAG works.",
    max_steps=10
)
            │
            ▼
Function receives arguments
            │
            ▼
Creates a new dictionary
            │
            ▼
Returns the dictionary
            │
            ▼
Dictionary stored in state variable
            │
            ▼
pprint(state)
```

### Agentic AI concept

Before an AI agent begins planning, retrieving documents, or executing tools, it needs an initial state.

We have now created that initial state and provided an execution budget of ten steps.

---

## Exercise 2 — Dictionary access

### Objective

Print only the following three values from the state:

- `user_request`
- `current_step`
- `max_steps`

### Jupyter Notebook — Cell 3

```python
state = create_state(
    "Explain how RAG works.",
    max_steps=10
)

print("User Request:", state["user_request"])

print("Current Step:", state["current_step"])

print("Maximum Steps:", state["max_steps"])
```

### Expected output

```text
User Request: Explain how RAG works.
Current Step: 0
Maximum Steps: 10
```

### Line-by-line explanation

#### Creating the state

```python
state = create_state(
    "Explain how RAG works.",
    max_steps=10
)
```

This creates a fresh state dictionary using the same logic as Exercise 1.

#### Accessing the user request

```python
print("User Request:", state["user_request"])
```

There are two arguments inside the `print()` function.

The first argument:

```python
"User Request:"
```

is a string that acts as a label.

The second argument:

```python
state["user_request"]
```

accesses the value associated with the `"user_request"` key inside the dictionary.

Python retrieves:

```python
"Explain how RAG works."
```

By default, `print()` inserts a space between its arguments.

#### Accessing the current step

```python
print("Current Step:", state["current_step"])
```

Python accesses the `"current_step"` key.

Its initial value is:

```python
0
```

#### Accessing the maximum steps

```python
print("Maximum Steps:", state["max_steps"])
```

Python retrieves the maximum number of steps stored in the state.

Its value is:

```python
10
```

### Simple mental diagram

```text
state dictionary
│
├── user_request ──────► "Explain how RAG works."
│
├── current_step ──────► 0
│
└── max_steps ─────────► 10
```

### Additional Python concept — Storing dictionary values in variables

We can also write the same logic in a different way.

```python
user_request = state["user_request"]

current_step = state["current_step"]

max_steps = state["max_steps"]

print(user_request)
print(current_step)
print(max_steps)
```

Expected output:

```text
Explain how RAG works.
0
10
```

Here, we first extract the values from the dictionary and store them in separate variables.

This is particularly useful when those values need to be passed into another function.

For example:

```python
user_request = state["user_request"]
```

A real AI agent could pass this variable into its planner.

### Agentic AI concept

Different components of an agent may need different information from the state.

| Component | Information it might access |
|---|---|
| Planner | `user_request` |
| Execution controller | `current_step` |
| Step-limit checker | `max_steps` |
| Tool executor | Selected action |
| Answer generator | `observations` |

Learning how to extract dictionary values is fundamental to understanding how these components communicate through shared state.

---

## Exercise 3 — Action tracking

### Objective

Record three different actions inside the state and print the actions list.

We will simulate the following RAG operations:

1. Rewrite the user's query.
2. Retrieve relevant documents.
3. Rerank the retrieved documents.

### Jupyter Notebook — Cell 4

```python
state = create_state(
    "Explain semantic search."
)

add_action(state, "rewrite_query")

add_action(state, "retrieve_documents")

add_action(state, "rerank_documents")

print(state["actions"])
```

### Expected output

```python
['rewrite_query', 'retrieve_documents', 'rerank_documents']
```

### Line-by-line explanation

#### Initialize the state

```python
state = create_state(
    "Explain semantic search."
)
```

This creates a new state dictionary.

Initially:

```python
"actions": []
```

The actions list is empty.

#### Record the first action

```python
add_action(state, "rewrite_query")
```

This calls the following original function:

```python
def add_action(state, action):
    state["actions"].append(action)
```

Internally:

```python
action = "rewrite_query"
```

The function executes:

```python
state["actions"].append("rewrite_query")
```

The updated list becomes:

```python
["rewrite_query"]
```

#### Record the second action

```python
add_action(state, "retrieve_documents")
```

The function receives:

```python
action = "retrieve_documents"
```

The updated list becomes:

```python
[
    "rewrite_query",
    "retrieve_documents"
]
```

#### Record the third action

```python
add_action(state, "rerank_documents")
```

The updated list becomes:

```python
[
    "rewrite_query",
    "retrieve_documents",
    "rerank_documents"
]
```

#### Print the actions

```python
print(state["actions"])
```

Python accesses the list associated with the `"actions"` key and displays its contents.

### Visual execution process

```text
Initial actions list
[]
        │
        ▼ add_action(state, "rewrite_query")
["rewrite_query"]
        │
        ▼ add_action(state, "retrieve_documents")
["rewrite_query", "retrieve_documents"]
        │
        ▼ add_action(state, "rerank_documents")
["rewrite_query", "retrieve_documents", "rerank_documents"]
```

### Internal execution table

| Function call | Previous list length | New list length |
|---|---:|---:|
| Initial state | — | 0 |
| Add `rewrite_query` | 0 | 1 |
| Add `retrieve_documents` | 1 | 2 |
| Add `rerank_documents` | 2 | 3 |

### Additional practice — Count the recorded actions

```python
total_actions = len(state["actions"])

print("Total Actions:", total_actions)
```

Output:

```text
Total Actions: 3
```

The built-in `len()` function returns the number of elements inside the list.

### Important clarification

Although three actions have been recorded, the current step is still zero.

```python
print(state["current_step"])
```

Output:

```text
0
```

Why?

Because `add_action()` only updates the actions list.

It does not execute the action, record its observation, or increase the current step.

Those responsibilities belong to different functions.

This separation of responsibilities is important in modular software development.

---
# Phase 3 — Observation tracking and execution steps

## Exercise 4 — Observation tracking

### Objective

Record an observation for each of three actions.

In this exercise, you will learn how to work with:

- Dictionaries.
- Lists of dictionaries.
- Nested data structures.
- Function parameters and arguments.
- Action-observation relationships.

We will simulate a simple RAG pipeline.

### Jupyter Notebook — Cell 5

```python
state = create_state(
    "Explain semantic search."
)

add_action(state, "rewrite_query")

record_observation(
    state,
    "rewrite_query",
    "What is semantic search and how does it work?"
)

add_action(state, "retrieve_documents")

record_observation(
    state,
    "retrieve_documents",
    "Retrieved 5 relevant documents."
)

add_action(state, "rerank_documents")

record_observation(
    state,
    "rerank_documents",
    "Selected the 2 most relevant documents."
)

pprint(state["observations"], sort_dicts=False)
```

### Expected output

```python
[{'step': 0,
  'action': 'rewrite_query',
  'observation': 'What is semantic search and how does it work?'},
 {'step': 0,
  'action': 'retrieve_documents',
  'observation': 'Retrieved 5 relevant documents.'},
 {'step': 0,
  'action': 'rerank_documents',
  'observation': 'Selected the 2 most relevant documents.'}]
```

### Line-by-line explanation

#### Step 1 — Initialize the state

```python
state = create_state(
    "Explain semantic search."
)
```

This creates a new state.

Initially:

```python
"actions": [],
"observations": [],
"current_step": 0
```

#### Step 2 — Record the first action

```python
add_action(state, "rewrite_query")
```

This adds the action name to the actions list.

```python
"actions": ["rewrite_query"]
```

#### Step 3 — Record the first observation

```python
record_observation(
    state,
    "rewrite_query",
    "What is semantic search and how does it work?"
)
```

Recall our original function:

```python
def record_observation(state, action, observation):
    state["observations"].append(
        {
            "step": state["current_step"],
            "action": action,
            "observation": observation
        }
    )
```

The function receives three arguments.

| Parameter | Argument value |
|---|---|
| `state` | Existing state dictionary |
| `action` | `"rewrite_query"` |
| `observation` | `"What is semantic search and how does it work?"` |

Internally, Python creates the following dictionary:

```python
{
    "step": 0,
    "action": "rewrite_query",
    "observation": "What is semantic search and how does it work?"
}
```

The entire dictionary is appended to the observations list.

```python
"observations": [
    {
        "step": 0,
        "action": "rewrite_query",
        "observation": "What is semantic search and how does it work?"
    }
]
```

#### Step 4 — Record the second action

```python
add_action(state, "retrieve_documents")
```

The actions list now contains two elements.

```python
[
    "rewrite_query",
    "retrieve_documents"
]
```

#### Step 5 — Record the second observation

```python
record_observation(
    state,
    "retrieve_documents",
    "Retrieved 5 relevant documents."
)
```

Python creates another dictionary.

```python
{
    "step": 0,
    "action": "retrieve_documents",
    "observation": "Retrieved 5 relevant documents."
}
```

This new dictionary is appended to the existing observations list.

The previous dictionary is not removed or replaced.

#### Step 6 — Record the third action

```python
add_action(state, "rerank_documents")
```

Python adds the third action to the actions list.

#### Step 7 — Record the third observation

```python
record_observation(
    state,
    "rerank_documents",
    "Selected the 2 most relevant documents."
)
```

Python creates and appends a third observation dictionary.

#### Step 8 — Display the observations

```python
pprint(state["observations"], sort_dicts=False)
```

This retrieves the observations list from the state dictionary and displays all three dictionaries.

### Understanding the nested data structure

```text
state
│
├── actions
│   ├── Index 0: rewrite_query
│   ├── Index 1: retrieve_documents
│   └── Index 2: rerank_documents
│
└── observations
    │
    ├── Index 0
    │   ├── step: 0
    │   ├── action: rewrite_query
    │   └── observation: Rewritten query
    │
    ├── Index 1
    │   ├── step: 0
    │   ├── action: retrieve_documents
    │   └── observation: Retrieved documents
    │
    └── Index 2
        ├── step: 0
        ├── action: rerank_documents
        └── observation: Selected documents
```

### Important question — Why are all observation steps zero?

You may have noticed that all three observation dictionaries contain:

```python
"step": 0
```

Shouldn't they contain zero, one, and two?

The reason is that we have not called:

```python
next_step(state)
```

after recording each observation.

The `record_observation()` function retrieves the current step using:

```python
state["current_step"]
```

Since the current step never changed, all three observations were recorded at step zero.

This is not a Python error. It accurately reflects how we called the functions.

We will improve this execution sequence in Exercise 5.

### Agentic AI concept

An action tells us what the agent selected.

An observation tells us what information was received.

Keeping these two pieces of information associated with each other makes it possible to inspect an agent's execution history.

In this exercise, the RAG results are simulated strings. No actual document retrieval or reranking is performed.

---

## Exercise 5 — Step management

### Objective

Call `next_step()` after recording each observation.

This exercise connects action recording, observation recording, and execution-step management.

### Jupyter Notebook — Cell 6

```python
state = create_state(
    "Explain semantic search.",
    max_steps=5
)


# First execution iteration

add_action(state, "rewrite_query")

record_observation(
    state,
    "rewrite_query",
    "What is semantic search?"
)

next_step(state)


# Second execution iteration

add_action(state, "retrieve_documents")

record_observation(
    state,
    "retrieve_documents",
    "Retrieved 5 relevant documents."
)

next_step(state)


# Third execution iteration

add_action(state, "rerank_documents")

record_observation(
    state,
    "rerank_documents",
    "Selected 2 relevant documents."
)

next_step(state)


# Display the complete state

pprint(state, sort_dicts=False)
```

### Expected output

```python
{'user_request': 'Explain semantic search.',
 'current_step': 3,
 'max_steps': 5,
 'actions': ['rewrite_query',
             'retrieve_documents',
             'rerank_documents'],
 'observations': [
     {'step': 0,
      'action': 'rewrite_query',
      'observation': 'What is semantic search?'},
     {'step': 1,
      'action': 'retrieve_documents',
      'observation': 'Retrieved 5 relevant documents.'},
     {'step': 2,
      'action': 'rerank_documents',
      'observation': 'Selected 2 relevant documents.'}
 ],
 'finished': False,
 'final_answer': ''}
```

### Line-by-line explanation

#### Initialize the state

```python
state = create_state(
    "Explain semantic search.",
    max_steps=5
)
```

This creates the initial state with:

```python
current_step = 0
max_steps = 5
```

#### Understanding the comments

```python
# First execution iteration
```

A line beginning with `#` is a Python comment.

Python does not execute comments.

Comments help developers understand the purpose of the following code.

### First execution iteration

```python
add_action(state, "rewrite_query")
```

Records the first action.

```python
record_observation(
    state,
    "rewrite_query",
    "What is semantic search?"
)
```

Records the first observation.

Because the current step is zero, the observation contains:

```python
"step": 0
```

Now:

```python
next_step(state)
```

Calls the original function:

```python
def next_step(state):
    state["current_step"] += 1
```

Internally:

```python
state["current_step"] = state["current_step"] + 1
```

Substituting the existing value:

```python
state["current_step"] = 0 + 1
```

The current step becomes:

```python
1
```

### Second execution iteration

```python
add_action(state, "retrieve_documents")
```

Records the second action.

```python
record_observation(
    state,
    "retrieve_documents",
    "Retrieved 5 relevant documents."
)
```

Records the second observation.

This time:

```python
state["current_step"] = 1
```

Therefore, the second observation contains:

```python
"step": 1
```

Next:

```python
next_step(state)
```

Increases the counter:

```python
1 + 1 = 2
```

### Third execution iteration

```python
add_action(state, "rerank_documents")
```

Records the third action.

```python
record_observation(
    state,
    "rerank_documents",
    "Selected 2 relevant documents."
)
```

Records the third observation at step two.

```python
next_step(state)
```

Increases the counter:

```python
2 + 1 = 3
```

Finally:

```python
pprint(state, sort_dicts=False)
```

Displays the complete state dictionary.

### Complete internal execution table

| Operation | Current step before | Recorded observation step | Current step after |
|---|---:|---:|---:|
| Create state | — | — | 0 |
| First action | 0 | — | 0 |
| First observation | 0 | 0 | 0 |
| First `next_step()` | 0 | — | 1 |
| Second action | 1 | — | 1 |
| Second observation | 1 | 1 | 1 |
| Second `next_step()` | 1 | — | 2 |
| Third action | 2 | — | 2 |
| Third observation | 2 | 2 | 2 |
| Third `next_step()` | 2 | — | 3 |

### Simple mental diagram

```text
Iteration 1 — current_step = 0
Action: rewrite_query
Observation: What is semantic search?
Recorded observation step = 0
        │
        ▼ next_step() → 1
Iteration 2 — current_step = 1
Action: retrieve_documents
Observation: Retrieved 5 relevant documents.
Recorded observation step = 1
        │
        ▼ next_step() → 2
Iteration 3 — current_step = 2
Action: rerank_documents
Observation: Selected 2 relevant documents.
Recorded observation step = 2
        │
        ▼ next_step() → 3
Final current_step = 3
Three execution iterations completed
```

### Comparing Exercise 4 and Exercise 5

| Feature | Exercise 4 | Exercise 5 |
|---|---|---|
| Total actions | 3 | 3 |
| Total observations | 3 | 3 |
| `next_step()` called | No | Yes |
| Observation steps | 0, 0, 0 | 0, 1, 2 |
| Final current step | 0 | 3 |

**The observation step identifies the iteration during which the observation was recorded, while the current step can represent the number of completed iterations when we increment it after each iteration.**

This is why the current step is three, while the last recorded observation step is two.

---

## Exercise 6 — Nested dictionary access

### Objective

Extract the action and observation from the second observation dictionary.

This exercise is particularly important because nested data structures are frequently used in MCP, RAG, FastAPI, MongoDB, and LLM API responses.

### Jupyter Notebook — Cell 7

```python
state = create_state(
    "Calculate 10 + 20 and multiply the result by 2."
)

add_action(state, "addition")

record_observation(
    state,
    "addition",
    30
)

next_step(state)

add_action(state, "multiplication")

record_observation(
    state,
    "multiplication",
    60
)

next_step(state)


second_observation = state["observations"][1]

action = second_observation["action"]

observation = second_observation["observation"]

print("Action:", action)

print("Observation:", observation)
```

### Expected output

```text
Action: multiplication
Observation: 60
```

### Line-by-line explanation

#### Preparing the state

```python
state = create_state(
    "Calculate 10 + 20 and multiply the result by 2."
)
```

Creates the initial state.

```python
add_action(state, "addition")
```

Records the addition action.

```python
record_observation(
    state,
    "addition",
    30
)
```

Stores the simulated result of the addition.

Notice that the observation is an integer rather than a string.

```python
next_step(state)
```

Increases the counter to one.

```python
add_action(state, "multiplication")
```

Records the multiplication action.

```python
record_observation(
    state,
    "multiplication",
    60
)
```

Stores the simulated multiplication result.

```python
next_step(state)
```

Increases the counter to two.

At this stage, our observations list contains:

```python
[
    {
        "step": 0,
        "action": "addition",
        "observation": 30
    },
    {
        "step": 1,
        "action": "multiplication",
        "observation": 60
    }
]
```

#### Extracting the second observation

```python
second_observation = state["observations"][1]
```

This is the most important line in this exercise.

Let's break it into three smaller parts.

**Part 1 — `state`**

The main dictionary that contains all agent information.

**Part 2 — `state["observations"]`**

Accesses the entire observations list.

**Part 3 — `[1]`**

Accesses the second element inside the list.

Python list indexing begins at zero.

| List index | Element position |
|---|---|
| `[0]` | First element |
| `[1]` | Second element |
| `[2]` | Third element |
| `[3]` | Fourth element |
| `[-1]` | Last element |

Therefore:

```python
second_observation = state["observations"][1]
```

stores the following dictionary inside the `second_observation` variable:

```python
{
    "step": 1,
    "action": "multiplication",
    "observation": 60
}
```

#### Extracting the action

```python
action = second_observation["action"]
```

Accesses the `"action"` key inside the second observation dictionary.

The result is:

```python
"multiplication"
```

#### Extracting the observation

```python
observation = second_observation["observation"]
```

Accesses the `"observation"` key.

The result is:

```python
60
```

#### Displaying the values

```python
print("Action:", action)

print("Observation:", observation)
```

Displays both extracted values with descriptive labels.

### Interactive nested dictionary explorer

**Explore the observation dictionary**

Select the list index: `[0] — First` or `[1] — Second`.

```text
state["observations"]
│
├── [0] — First
│   ├── step: 0
│   ├── action: "addition"
│   └── observation: 30
│
└── [1] — Second
    ├── step: 1
    ├── action: "multiplication"
    └── observation: 60
```

Select the dictionary key: `step`, `action`, or `observation`.

| Python expression | Returned value | Python data type |
|---|---|---|
| `state["observations"][0]["step"]` | `0` | `int` |
| `state["observations"][0]["action"]` | `"addition"` | `str` |
| `state["observations"][0]["observation"]` | `30` | `int` |
| `state["observations"][1]["step"]` | `1` | `int` |
| `state["observations"][1]["action"]` | `"multiplication"` | `str` |
| `state["observations"][1]["observation"]` | `60` | `int` |

### Alternative — Direct dictionary access

Instead of creating an intermediate variable:

```python
second_observation = state["observations"][1]
```

we can access the values directly.

```python
print(state["observations"][1]["action"])

print(state["observations"][1]["observation"])
```

Output:

```text
multiplication
60
```

Both approaches are correct.

However, the first approach is often easier for beginners to understand and debug.

### Additional practice — Access the most recent observation

```python
latest_result = state["observations"][-1]["observation"]

print(latest_result)
```

Output:

```text
60
```

The index `-1` accesses the last element of a non-empty list.

### What if the observations list is empty?

The following code would raise an `IndexError`:

```python
state = create_state("Calculate something.")

print(state["observations"][-1])
```

Because there are no elements inside the observations list.

A safer version is:

```python
state = create_state("Calculate something.")

if state["observations"]:
    print(state["observations"][-1]["observation"])
else:
    print("No observations available.")
```

Output:

```text
No observations available.
```

Python treats an empty list as false in a condition and a non-empty list as true.

### Agentic AI concept

A multi-step AI agent often needs to access the result of an earlier action before deciding what to do next.

For example:

```text
Addition tool
     │
     ▼
Observation: 30
     │
     ▼
Access previous observation
     │
     ▼
Multiplication tool
     │
     ▼
Observation: 60
```

This is one of the fundamental ideas behind multi-step agent execution.

---
# Phase 4 — Python loops, list comprehension, and answer generation

## Exercise 7 — Accessing all observations using a `for` loop

### Objective

Print all recorded observations using a Python `for` loop.

In Exercise 6, we accessed individual observations using list indexes.

However, in a real AI agent, we may not know in advance how many observations will be recorded.

There might be two observations, five observations, or ten observations.

Instead of manually accessing every index, we can use a `for` loop.

### Jupyter Notebook — Cell 8

```python
state = create_state(
    "Calculate three mathematical operations."
)

add_action(state, "addition")
record_observation(state, "addition", 30)
next_step(state)

add_action(state, "multiplication")
record_observation(state, "multiplication", 60)
next_step(state)

add_action(state, "subtraction")
record_observation(state, "subtraction", 40)
next_step(state)


for item in state["observations"]:

    print("Step:", item["step"])

    print("Action:", item["action"])

    print("Observation:", item["observation"])

    print("------------------------")
```

### Expected output

```text
Step: 0
Action: addition
Observation: 30
------------------------
Step: 1
Action: multiplication
Observation: 60
------------------------
Step: 2
Action: subtraction
Observation: 40
------------------------
```

### Line-by-line explanation

#### Preparing the observations

The first part of the code uses the same three functions we have already studied.

```python
add_action(state, "addition")
record_observation(state, "addition", 30)
next_step(state)
```

Records the addition action, stores its simulated result, and increases the current step.

```python
add_action(state, "multiplication")
record_observation(state, "multiplication", 60)
next_step(state)
```

Records the multiplication action, stores its simulated result, and increases the current step.

```python
add_action(state, "subtraction")
record_observation(state, "subtraction", 40)
next_step(state)
```

Records the subtraction action, stores its simulated result, and increases the current step.

The observations list now contains three dictionaries.

### Understanding the `for` loop

```python
for item in state["observations"]:
```

This line contains four important parts.

| Part | Responsibility |
|---|---|
| `for` | Python keyword used to start a loop |
| `item` | Temporary variable representing the current element |
| `in` | Connects the loop variable to the iterable |
| `state["observations"]` | The list over which Python will iterate |

The variable name `item` is not a special Python keyword.

We could also write:

```python
for observation in state["observations"]:
```

Or:

```python
for record in state["observations"]:
```

All three versions are valid as long as we use the corresponding variable name inside the loop.

### Understanding the loop body

```python
    print("Step:", item["step"])
```

Extracts the step from the current dictionary.

```python
    print("Action:", item["action"])
```

Extracts the action from the current dictionary.

```python
    print("Observation:", item["observation"])
```

Extracts the result from the current dictionary.

```python
    print("------------------------")
```

Displays a separator after each observation.

The indentation tells Python that all four print statements belong to the loop.

### Internal execution — First iteration

Python takes the first dictionary from the list and assigns it to `item`.

```python
item = {
    "step": 0,
    "action": "addition",
    "observation": 30
}
```

Now:

```python
item["step"]
```

returns:

```python
0
```

Similarly:

```python
item["action"]
```

returns:

```python
"addition"
```

And:

```python
item["observation"]
```

returns:

```python
30
```

The print statements execute.

### Internal execution — Second iteration

Python automatically assigns the second dictionary to `item`.

```python
item = {
    "step": 1,
    "action": "multiplication",
    "observation": 60
}
```

The same print statements execute again, but this time they access the second dictionary.

### Internal execution — Third iteration

Python assigns the third dictionary to `item`.

```python
item = {
    "step": 2,
    "action": "subtraction",
    "observation": 40
}
```

The print statements execute again.

After the third iteration, there are no remaining elements in the list, so the loop ends automatically.

### Interactive `for` loop execution

**Python for loop simulator**

```text
state["observations"]
Index 0: addition        30
Index 1: multiplication  60
Index 2: subtraction     40
```

| Stage | Current value of item | Output accumulated after processing elements |
|---|---|---|
| Iteration 1 of 3 | `{"step": 0, "action": "addition", "observation": 30}` | No output yet. |
| Iteration 2 of 3 | `{"step": 1, "action": "multiplication", "observation": 60}` | Step 0: addition, 30 |
| Iteration 3 of 3 | `{"step": 2, "action": "subtraction", "observation": 40}` | Steps 0–1: addition, 30; multiplication, 60 |
| Completed | No more elements. The loop has ended. | Steps 0–2: addition, 30; multiplication, 60; subtraction, 40 |

```text
Execute iteration 1
Step: 0
Action: addition
Observation: 30
------------------------
        │
        ▼
Execute iteration 2
Step: 1
Action: multiplication
Observation: 60
------------------------
        │
        ▼
Execute iteration 3
Step: 2
Action: subtraction
Observation: 40
------------------------
        │
        ▼
No more elements. The loop has ended.
```

### Internal execution table

| Iteration | Value of `item["action"]` | Value of `item["observation"]` |
|---:|---|---:|
| 1 | `addition` | 30 |
| 2 | `multiplication` | 60 |
| 3 | `subtraction` | 40 |
| End | No remaining element | Loop stops |

### Additional Python logic — Filtering observations using a condition

Suppose we want to print only observations whose result is greater than 35.

```python
for item in state["observations"]:

    if item["observation"] > 35:

        print(
            item["action"],
            item["observation"]
        )
```

Expected output:

```text
multiplication 60
subtraction 40
```

#### Understanding the condition

```python
if item["observation"] > 35:
```

This checks whether the current observation value is greater than 35.

| Observation | Condition | Result |
|---:|---|---|
| 30 | `30 > 35` | `False` — skipped |
| 60 | `60 > 35` | `True` — printed |
| 40 | `40 > 35` | `True` — printed |

This example works because all three observation values are integers.

### Agentic AI concept

A real agent may iterate over its observations to inspect previous results, prepare an execution summary, identify errors, or gather information for the final answer.

Learning how to combine a `for` loop with conditions is particularly useful when processing tool results and retrieved documents.

---

## Exercise 8 — Extracting observation values using list comprehension

### Objective

Extract only the observation values from the observations list and store them inside a new list.

We do not want the step numbers or action names.

We only want the results.

### Jupyter Notebook — Cell 9

```python
state = create_state(
    "Perform mathematical operations."
)

add_action(state, "addition")
record_observation(state, "addition", 30)
next_step(state)

add_action(state, "multiplication")
record_observation(state, "multiplication", 60)
next_step(state)

add_action(state, "subtraction")
record_observation(state, "subtraction", 40)
next_step(state)


results = [
    item["observation"]
    for item in state["observations"]
]

print(results)
```

### Expected output

```python
[30, 60, 40]
```

### Line-by-line explanation

The state preparation code records three actions and their corresponding observations, just as we did in Exercise 7.

Our focus is the following expression:

```python
results = [
    item["observation"]
    for item in state["observations"]
]
```

This is called a **list comprehension**.

A list comprehension provides a concise way to create a new list by processing elements from an existing iterable.

### First understand the traditional approach

Before understanding list comprehension, consider the equivalent `for` loop.

```python
results = []

for item in state["observations"]:

    results.append(
        item["observation"]
    )

print(results)
```

Output:

```python
[30, 60, 40]
```

#### Line 1

```python
results = []
```

Creates an empty list.

#### Line 2

```python
for item in state["observations"]:
```

Iterates over all dictionaries inside the observations list.

#### Line 3

```python
results.append(
    item["observation"]
)
```

Extracts the observation value from the current dictionary and appends it to the results list.

### Internal execution of the traditional loop

| Iteration | Current observation | Operation | Updated `results` |
|---|---:|---|---|
| Initial | — | Create empty list | `[]` |
| 1 | 30 | `results.append(30)` | `[30]` |
| 2 | 60 | `results.append(60)` | `[30, 60]` |
| 3 | 40 | `results.append(40)` | `[30, 60, 40]` |

Now let's return to the list comprehension.

```python
results = [
    item["observation"]
    for item in state["observations"]
]
```

### Breaking down the list comprehension

```text
results = [
    item["observation"]
    │
    └── Expression: What value to extract

    for item in state["observations"]
    │
    └── Iteration: Where to get each item
]
```

#### Part 1 — The iterable

```python
state["observations"]
```

This is the original list containing three dictionaries.

#### Part 2 — The iteration

```python
for item in state["observations"]
```

Python accesses each dictionary one by one.

#### Part 3 — The expression

```python
item["observation"]
```

For every dictionary, Python extracts the value associated with the `"observation"` key.

#### Part 4 — The square brackets

```python
[]
```

The square brackets indicate that the extracted values will be collected inside a new list.

#### Part 5 — The assignment

```python
results =
```

The newly created list is stored inside the `results` variable.

### Mental model of list comprehension

```text
Original observations list
│
├── {"action": "addition", "observation": 30, ...}
│                                      │
│                                      ▼
│                                      30
│
├── {"action": "multiplication", "observation": 60, ...}
│                                            │
│                                            ▼
│                                            60
│
└── {"action": "subtraction", "observation": 40, ...}
                                           │
                                           ▼
                                           40

                Collect all extracted values
                            │
                            ▼
                      [30, 60, 40]
```

### Additional scenario 1 — Extract only action names

```python
actions = [
    item["action"]
    for item in state["observations"]
]

print(actions)
```

Output:

```python
['addition', 'multiplication', 'subtraction']
```

Only the expression has changed.

Instead of:

```python
item["observation"]
```

we are extracting:

```python
item["action"]
```

### Additional scenario 2 — Extract only step numbers

```python
steps = [
    item["step"]
    for item in state["observations"]
]

print(steps)
```

Output:

```python
[0, 1, 2]
```

### Additional scenario 3 — Filter observations

Suppose we want to extract only those observation values that are greater than 35.

```python
results = [
    item["observation"]
    for item in state["observations"]
    if item["observation"] > 35
]

print(results)
```

Output:

```python
[60, 40]
```

This list comprehension contains an additional condition.

```python
if item["observation"] > 35
```

Python evaluates this condition for each dictionary before including the value in the new list.

### Interactive list comprehension practice

**Filter observation values**

Include results greater than: 35

| Value | Condition | Result |
|---:|---|---|
| 30 | `30 > 35` | False — skip |
| 60 | `60 > 35` | True — include |
| 40 | `40 > 35` | True — include |

**Resulting list**

```python
[60, 40]
```

```python
results = [
    item["observation"]
    for item in state["observations"]
    if item["observation"] > 35
]
```

| Include results greater than | Resulting list |
|---:|---|
| 0 | `[30, 60, 40]` |
| 5 | `[30, 60, 40]` |
| 10 | `[30, 60, 40]` |
| 15 | `[30, 60, 40]` |
| 20 | `[30, 60, 40]` |
| 25 | `[30, 60, 40]` |
| 30 | `[60, 40]` |
| 35 | `[60, 40]` |
| 40 | `[60]` |
| 45 | `[60]` |
| 50 | `[60]` |
| 55 | `[60]` |
| 60 | `[]` |
| 65 | `[]` |
| 70 | `[]` |

### Additional scenario 4 — Transform each observation

```python
doubled_results = [
    item["observation"] * 2
    for item in state["observations"]
]

print(doubled_results)
```

Output:

```python
[60, 120, 80]
```

Here, instead of simply extracting the observation, we multiply each value by two.

The original observations remain unchanged because we are creating a new list.

### Additional scenario 5 — Extract a smaller dictionary

```python
results = [
    {
        "tool": item["action"],
        "result": item["observation"]
    }
    for item in state["observations"]
]

pprint(results, sort_dicts=False)
```

Output:

```python
[{'tool': 'addition', 'result': 30},
 {'tool': 'multiplication', 'result': 60},
 {'tool': 'subtraction', 'result': 40}]
```

Here, the expression creates a new dictionary for every original observation.

We are transforming the original data into a simpler structure.

### Relationship with RAG

The same Python concept can be used to extract document content.

For example, given a list of LangChain document objects, an application might use:

```python
contents = [
    document.page_content
    for document in retrieved_documents
]
```

This is a conceptual RAG example, not a runnable cell in our current notebook because we have not created those document objects.

The underlying Python logic is the same: iterate over a collection, extract the required information, and create a new list.

---

## Exercise 9 — Combining observation strings using `join()`

### Objective

Combine all observation strings into one final answer using Python's `join()` method.

This exercise directly connects Python list processing with final answer generation in Agentic AI.

### Jupyter Notebook — Cell 10

```python
state = create_state(
    "Generate a password and tell me the current time."
)

add_action(state, "generate_password")

record_observation(
    state,
    "generate_password",
    "Password : X#8Lm@4P"
)

next_step(state)


add_action(state, "get_current_time")

record_observation(
    state,
    "get_current_time",
    "Current Time : 10:35 AM"
)

next_step(state)


results = [
    item["observation"]
    for item in state["observations"]
]

final_answer = "\n".join(results)

finish(state, final_answer)

print(state["final_answer"])
```

### Expected output

```text
Password : X#8Lm@4P
Current Time : 10:35 AM
```

As in your original `test_state.py`, the password and time are predefined demonstration values, not real tool results.

### Line-by-line explanation

#### Record the first action and observation

```python
add_action(state, "generate_password")
```

Stores the password-generation action.

```python
record_observation(
    state,
    "generate_password",
    "Password : X#8Lm@4P"
)
```

Stores the simulated password result.

```python
next_step(state)
```

Increases the current step to one.

#### Record the second action and observation

```python
add_action(state, "get_current_time")
```

Stores the time-retrieval action.

```python
record_observation(
    state,
    "get_current_time",
    "Current Time : 10:35 AM"
)
```

Stores the simulated time result.

```python
next_step(state)
```

Increases the current step to two.

#### Extract the observation strings

```python
results = [
    item["observation"]
    for item in state["observations"]
]
```

This list comprehension extracts the two observation values.

The resulting list is:

```python
[
    "Password : X#8Lm@4P",
    "Current Time : 10:35 AM"
]
```

#### Combine the observation strings

```python
final_answer = "\n".join(results)
```

This is the most important line in this exercise.

Let's understand every part.

```python
"\n"
```

Represents a newline character.

```python
.join()
```

Is a built-in Python string method used to combine strings from an iterable.

```python
results
```

Contains the strings that need to be combined.

Python combines both strings and inserts the newline character between them.

The returned value is stored in the `final_answer` variable.

### Difference between a list and a string

Before using `join()`:

```python
results = [
    "Password : X#8Lm@4P",
    "Current Time : 10:35 AM"
]
```

Data type:

```python
list
```

After using `join()`:

```python
final_answer = "Password : X#8Lm@4P\nCurrent Time : 10:35 AM"
```

Data type:

```python
str
```

You can verify this using:

```python
print(type(results))

print(type(final_answer))
```

Output:

```text
<class 'list'>
<class 'str'>
```

### Understanding `join()` with different separators

**Python join() simulator**

Original list

```python
["Python", "FastAPI", "LangGraph"]
```

Select a separator:

| Separator | Python expression | Output |
|---|---|---|
| Newline — `"\n"` | `"\n".join(words)` | `Python\nFastAPI\nLangGraph` |
| Space — `" "` | `" ".join(words)` | `Python FastAPI LangGraph` |
| Comma — `", "` | `", ".join(words)` | `Python, FastAPI, LangGraph` |
| Pipe — `" \| "` | `" \| ".join(words)` | `Python \| FastAPI \| LangGraph` |
| Empty string — `""` | `"".join(words)` | `PythonFastAPILangGraph` |

Output for the newline separator:

```text
Python
FastAPI
LangGraph
```

Returned data type: str

### Understanding the `finish()` function

```python
finish(state, final_answer)
```

Calls our original function:

```python
def finish(state, answer):
    state["final_answer"] = answer
    state["finished"] = True
```

The final answer is passed as the second argument.

Internally:

```python
state["final_answer"] = final_answer
```

stores the generated string in the state.

Then:

```python
state["finished"] = True
```

marks the task as completed.

Finally:

```python
print(state["final_answer"])
```

retrieves the completed answer and displays it.

### Complete answer generation pipeline

```text
Observations list
[
    {"observation": "Password : X#8Lm@4P", ...},
    {"observation": "Current Time : 10:35 AM", ...}
]
        │
        ▼ Extract with list comprehension
Results list
[
    "Password : X#8Lm@4P",
    "Current Time : 10:35 AM"
]
        │
        ▼ Combine using "\n".join(results)
Final answer string
Password : X#8Lm@4P
Current Time : 10:35 AM
        │
        ▼ finish(state, final_answer)
Answer stored in state
finished = True
```

### Common beginner mistake — Joining integers

Consider the following code:

```python
results = [30, 60, 40]

final_answer = "\n".join(results)
```

This raises a `TypeError` because `join()` requires each element to be a string.

The correct approach is to convert the integers into strings.

```python
results = [30, 60, 40]

string_results = [
    str(item)
    for item in results
]

final_answer = "\n".join(string_results)

print(final_answer)
```

Output:

```text
30
60
40
```

Internally:

```python
[30, 60, 40]
```

is converted into:

```python
["30", "60", "40"]
```

Then `join()` combines the strings.

### Agentic AI concept

In your original `test_state.py`, the final answer was manually provided.

In this improved example, the final answer is constructed dynamically from the recorded observations.

This is a fundamental step toward observation-based answer generation.

A production RAG agent might pass the extracted observations or documents to an LLM to generate a more meaningful response, rather than simply joining them together.

---
# Phase 5 — Boolean logic and agent execution loops

## Exercise 10 — Understanding Boolean conditions using `can_continue()`

### Objective

Call `can_continue()` before and after calling `finish()`.

This exercise teaches you how an AI agent determines whether it is allowed to continue executing its task.

### Jupyter Notebook — Cell 11

```python
state = create_state(
    "Explain Agentic AI.",
    max_steps=5
)

print("Before finishing:", can_continue(state))

finish(
    state,
    "Agentic AI can perform tasks using planning and tools."
)

print("After finishing:", can_continue(state))

print("Current Step:", state["current_step"])

print("Finished:", state["finished"])
```

### Expected output

```text
Before finishing: True
After finishing: False
Current Step: 0
Finished: True
```

### Line-by-line explanation

#### Initialize the state

```python
state = create_state(
    "Explain Agentic AI.",
    max_steps=5
)
```

Creates the initial state.

The important values for this exercise are:

```python
{
    "current_step": 0,
    "max_steps": 5,
    "finished": False
}
```

#### Check whether the agent can continue

```python
print("Before finishing:", can_continue(state))
```

Python calls the original function:

```python
def can_continue(state):
    return (
        not state["finished"]
        and state["current_step"] < state["max_steps"]
    )
```

This function evaluates two conditions.

### Condition 1 — The task must not be finished

```python
not state["finished"]
```

Initially:

```python
state["finished"] = False
```

Therefore:

```python
not False
```

returns:

```python
True
```

### Condition 2 — The current step must be smaller than the maximum steps

```python
state["current_step"] < state["max_steps"]
```

Substituting the actual values:

```python
0 < 5
```

returns:

```python
True
```

### Combining both conditions

```python
not False and 0 < 5
```

Becomes:

```python
True and True
```

Final result:

```python
True
```

Therefore, the agent is allowed to continue.

#### Mark the task as finished

```python
finish(
    state,
    "Agentic AI can perform tasks using planning and tools."
)
```

This executes:

```python
state["final_answer"] = answer
state["finished"] = True
```

The state is updated.

#### Check the continuation condition again

```python
print("After finishing:", can_continue(state))
```

Now the first condition becomes:

```python
not True
```

Which returns:

```python
False
```

Because the first condition is false, Python does not need to evaluate the second condition.

This is called **short-circuit evaluation**.

The final result is:

```python
False
```

#### Print the current step

```python
print("Current Step:", state["current_step"])
```

Output:

```text
Current Step: 0
```

Why is the current step still zero?

Because we never called:

```python
next_step(state)
```

The `finish()` function does not increase the current step.

#### Print the finished status

```python
print("Finished:", state["finished"])
```

Output:

```text
Finished: True
```

This confirms that the task has been marked as completed.

### Scenario 2 — Agent reaches its maximum steps

An agent can also stop because it has exhausted its execution budget.

### Additional Jupyter Notebook cell

```python
state = create_state(
    "Demonstrate execution limits.",
    max_steps=2
)

print("Initial:", can_continue(state))

next_step(state)

print("After Step 1:", can_continue(state))

next_step(state)

print("After Step 2:", can_continue(state))

print("Finished:", state["finished"])
```

### Expected output

```text
Initial: True
After Step 1: True
After Step 2: False
Finished: False
```

### Internal execution table

| Stage | Current step | Max steps | Finished | Boolean expression | Result |
|---|---:|---:|---|---|---|
| Initial | 0 | 2 | `False` | `True and 0 < 2` | `True` |
| Step 1 | 1 | 2 | `False` | `True and 1 < 2` | `True` |
| Step 2 | 2 | 2 | `False` | `True and 2 < 2` | `False` |

Notice that:

```python
can_continue(state)
```

returns `False`.

But:

```python
state["finished"]
```

also remains `False`.

This is a very important distinction.

The agent has exhausted its execution budget, but its task has not been marked as successfully completed.

### Interactive Boolean logic simulator

**Experiment with can_continue()**

```text
current_step = 0 (range: 0–10)
max_steps = 5 (range: 1–10)
finished = False
        │
        ▼
Condition 1: not finished → True
Condition 2: 0 < 5 → True
        │
        ▼
can_continue(state) → True
Execution is allowed to continue.
```

| current_step | max_steps | finished | Condition 1: not finished | Condition 2: current_step < max_steps | can_continue(state) |
|---:|---:|---|---|---|---|
| 0 | 5 | False | True | True | True |
| 1 | 5 | False | True | True | True |
| 4 | 5 | False | True | True | True |
| 5 | 5 | False | True | False | False |
| 6 | 5 | False | True | False | False |
| 0 | 5 | True | False | Skipped | False |
| 5 | 5 | True | False | Skipped | False |

```text
next_step()
    └── Increase current_step by 1 when execution is allowed.

finish()
    └── Set finished = True.

Reset
    └── current_step = 0, max_steps = 5, finished = False.
```

- True: Execution is allowed to continue.
- False (finished = True): The task is marked as finished.
- False (step limit): The maximum execution limit has been reached.

### Comparing the two stopping conditions

| Situation | `finished` | `can_continue()` |
|---|---|---|
| Agent is still working | `False` | `True` |
| Task completed successfully | `True` | `False` |
| Execution limit reached without completion | `False` | `False` |

### Agentic AI concept

An agent should generally stop executing when either:

- Its task has been completed.
- Its maximum execution budget has been exhausted.

Your `can_continue()` function provides the basic Python mechanism for checking these conditions.

However, the function only returns a Boolean value. It does not automatically stop the program. An execution controller must use the returned value.

---

## Exercise 11 — Managing repeated execution using a `while` loop

### Objective

Create a state with a maximum of five steps and use a `while` loop to increase the current step until the limit is reached.

This is one of the most important exercises because it introduces the basic architecture of an AI agent execution loop.

### Jupyter Notebook — Cell 12

```python
state = create_state(
    "Demonstrate the agent execution loop.",
    max_steps=5
)

while can_continue(state):

    print("Executing Step:", state["current_step"])

    next_step(state)


print("Agent execution stopped.")

print("Final Current Step:", state["current_step"])

print("Can Continue:", can_continue(state))
```

### Expected output

```text
Executing Step: 0
Executing Step: 1
Executing Step: 2
Executing Step: 3
Executing Step: 4
Agent execution stopped.
Final Current Step: 5
Can Continue: False
```

### Line-by-line explanation

#### Initialize the state

```python
state = create_state(
    "Demonstrate the agent execution loop.",
    max_steps=5
)
```

Creates a new state with:

```python
current_step = 0
max_steps = 5
finished = False
```

#### Define the `while` loop

```python
while can_continue(state):
```

The `while` keyword is used to repeat a block of code as long as a condition remains true.

Unlike a `for` loop, which commonly iterates over an existing collection, a `while` loop repeats based on a condition.

In this case, the condition is provided by the `can_continue()` function.

```python
can_continue(state)
```

Python calls this function before each iteration.

If it returns `True`, the loop body executes.

If it returns `False`, the loop stops.

#### Print the current step

```python
    print("Executing Step:", state["current_step"])
```

Displays the current execution step before it is increased.

#### Increase the execution counter

```python
    next_step(state)
```

Increases the counter by one.

This line is extremely important.

Without it, the current step would remain zero, and the continuation condition would remain true unless another operation changed the state.

#### Execute the statements outside the loop

```python
print("Agent execution stopped.")
```

Notice that this statement is not indented.

Therefore, it does not belong to the loop.

Python executes it only after the loop has ended.

The next two print statements display the final counter and the continuation status.

### Complete internal execution process

#### First iteration

```python
not False and 0 < 5
```

Result:

```python
True
```

The loop executes.

```text
Executing Step: 0
```

Then:

```python
next_step(state)
```

changes the current step to one.

#### Second iteration

```python
not False and 1 < 5
```

Result:

```python
True
```

The loop executes, prints step one, and increases the counter to two.

#### Third iteration

```python
not False and 2 < 5
```

Result:

```python
True
```

The loop executes, prints step two, and increases the counter to three.

#### Fourth iteration

```python
not False and 3 < 5
```

Result:

```python
True
```

The loop executes, prints step three, and increases the counter to four.

#### Fifth iteration

```python
not False and 4 < 5
```

Result:

```python
True
```

The loop executes, prints step four, and increases the counter to five.

#### Sixth condition check

```python
not False and 5 < 5
```

Becomes:

```python
True and False
```

Final result:

```python
False
```

Python does not execute the loop body again.

The program moves to the statements after the loop.

### Complete execution table

| Condition check | Current step before | Condition | Loop executes? | Current step after |
|---:|---:|---|---|---:|
| 1 | 0 | `0 < 5` | Yes | 1 |
| 2 | 1 | `1 < 5` | Yes | 2 |
| 3 | 2 | `2 < 5` | Yes | 3 |
| 4 | 3 | `3 < 5` | Yes | 4 |
| 5 | 4 | `4 < 5` | Yes | 5 |
| 6 | 5 | `5 < 5` | No | 5 |

The loop executes five times, although the condition is checked six times.

### Interactive execution loop simulator

**Simulate the while loop**

max_steps = 5 (range: 1–10)

| Execute next iteration | current_step | can_continue() | Progress |
|---|---:|---|---|
| Initial | 0 | True | 0/5 |
| 1 | 1 | True | 1/5 |
| 2 | 2 | True | 2/5 |
| 3 | 3 | True | 3/5 |
| 4 | 4 | True | 4/5 |
| 5 | 5 | False | 5/5 |

**Console output**

```text
Waiting for first iteration...
```

After executing all five iterations:

```text
Executing Step: 0
Executing Step: 1
Executing Step: 2
Executing Step: 3
Executing Step: 4
Agent execution stopped.
Final Current Step: 5
Can Continue: False
```

Each button click simulates one complete execution of the loop body.

### Scenario 2 — Complete the task before reaching the maximum steps

Suppose an agent is allowed to execute five iterations, but its task is completed after three iterations.

We do not want it to continue unnecessarily.

### Additional Jupyter Notebook cell

```python
state = create_state(
    "Complete the task after three steps.",
    max_steps=5
)

while can_continue(state):

    print("Executing Step:", state["current_step"])

    next_step(state)

    if state["current_step"] == 3:

        finish(
            state,
            "Task successfully completed."
        )


print("Final Answer:", state["final_answer"])

print("Current Step:", state["current_step"])

print("Can Continue:", can_continue(state))
```

### Expected output

```text
Executing Step: 0
Executing Step: 1
Executing Step: 2
Final Answer: Task successfully completed.
Current Step: 3
Can Continue: False
```

### Understanding the newly introduced condition

```python
if state["current_step"] == 3:
```

The `==` operator checks whether two values are equal.

It is different from the assignment operator `=`.

| Operator | Responsibility | Example |
|---|---|---|
| `=` | Assign a value | `number = 3` |
| `==` | Compare two values | `number == 3` |

After the first iteration:

```python
1 == 3
```

returns `False`.

After the second iteration:

```python
2 == 3
```

returns `False`.

After the third iteration:

```python
3 == 3
```

returns `True`.

Therefore, Python executes:

```python
finish(
    state,
    "Task successfully completed."
)
```

This changes:

```python
state["finished"] = True
```

When Python checks the `while` condition again:

```python
not True
```

returns `False`.

The loop stops even though two execution steps remain available.

### Scenario 3 — Combine actions, observations, and a `while` loop

Now let's make the exercise more realistic.

Instead of simply printing execution steps, we will create a list of simulated actions and results and process them using a `while` loop.

```python
state = create_state(
    "Process a RAG query.",
    max_steps=5
)

planned_actions = [
    {
        "action": "rewrite_query",
        "result": "Query rewritten successfully."
    },
    {
        "action": "retrieve_documents",
        "result": "Retrieved relevant documents."
    },
    {
        "action": "rerank_documents",
        "result": "Documents reranked successfully."
    }
]


while can_continue(state):

    index = state["current_step"]

    if index >= len(planned_actions):
        break

    current_action = planned_actions[index]

    action = current_action["action"]

    observation = current_action["result"]

    add_action(state, action)

    record_observation(
        state,
        action,
        observation
    )

    next_step(state)

    if state["current_step"] == len(planned_actions):

        results = [
            item["observation"]
            for item in state["observations"]
        ]

        final_answer = "\n".join(results)

        finish(state, final_answer)


print(state["final_answer"])
```

### Expected output

```text
Query rewritten successfully.
Retrieved relevant documents.
Documents reranked successfully.
```

### Line-by-line explanation of the new Python logic

```python
planned_actions = [
```

Creates a list containing the predefined actions that we want to process.

Each element is a dictionary containing an action and its simulated result.

```python
while can_continue(state):
```

Starts the execution loop.

```python
index = state["current_step"]
```

Retrieves the current step and uses it as a list index.

Initially:

```python
index = 0
```

```python
if index >= len(planned_actions):
    break
```

Checks whether the index has reached or exceeded the number of available actions.

The `break` keyword immediately exits the nearest enclosing loop.

This condition prevents Python from trying to access a list index that does not exist.

```python
current_action = planned_actions[index]
```

Retrieves the dictionary associated with the current step.

During the first iteration:

```python
current_action = planned_actions[0]
```

Which contains:

```python
{
    "action": "rewrite_query",
    "result": "Query rewritten successfully."
}
```

Next:

```python
action = current_action["action"]
```

Extracts the action name.

```python
observation = current_action["result"]
```

Extracts the predefined result.

```python
add_action(state, action)
```

Records the action.

```python
record_observation(
    state,
    action,
    observation
)
```

Records the result.

```python
next_step(state)
```

Increases the current execution counter.

```python
if state["current_step"] == len(planned_actions):
```

Checks whether all planned actions have been processed.

When the current step reaches three:

```python
3 == 3
```

returns `True`.

The list comprehension then extracts all observation values.

```python
results = [
    item["observation"]
    for item in state["observations"]
]
```

The `join()` method combines the extracted values.

```python
final_answer = "\n".join(results)
```

Finally:

```python
finish(state, final_answer)
```

Stores the generated answer and marks the agent as finished.

### Complete execution architecture

```text
create_state()
        │
        ▼
can_continue()? ─── False ──────────────────────┐
        │                                       │
       True                                     │
        │                                       │
        ▼                                       │
Get planned action and result                   │
        │                                       │
        ▼                                       │
add_action()                                    │
        │                                       │
        ▼                                       │
record_observation()                            │
        │                                       │
        ▼                                       │
next_step()                                     │
        │                                       │
        ▼                                       │
All actions completed?                          │
        │                                       │
        ├── No → Return to can_continue()       │
        │                                       │
       Yes                                      │
        │                                       │
        ▼                                       │
Combine observations                            │
finish()                                        │
        │                                       │
        ▼                                       ▼
Execution ends ◄────────────────────────────────┘
```

Simplified lifecycle for the predefined action sequence.

This example combines almost every Python concept we have studied so far.

| Python concept | Implementation |
|---|---|
| Lists | `planned_actions` |
| Dictionaries | Individual action information |
| List indexing | `planned_actions[index]` |
| Dictionary access | `current_action["action"]` |
| Functions | State management functions |
| Boolean logic | `can_continue()` |
| While loop | Repeated execution |
| Conditions | Checking task completion |
| `break` | Exiting the loop |
| List comprehension | Extracting observations |
| String methods | Combining results |

This is a basic simulated agent execution engine.

It is not yet an autonomous AI agent because the actions and results are predefined. However, the execution-control structure introduces concepts that are also used when developing real MCP and LangGraph agents.

---
# Phase 6 — Automated testing and state verification

## Exercise 12 — Verifying state behavior using assertions

### Objective

Write assertions to verify that the following state values are correct:

- Actions.
- Observations.
- Current step.
- Finished status.

In your original `test_state.py`, we used:

```python
print(state)
```

to inspect the results manually.

However, in professional software development, we often want Python to automatically verify whether our functions behave correctly.

This introduces the concept of **automated testing**.

### Understanding the `assert` keyword

Consider the following simple example.

```python
number = 10

assert number == 10

print("Test passed.")
```

Output:

```text
Test passed.
```

Python checks:

```python
number == 10
```

Since the condition is true, the program continues normally.

Now consider:

```python
number = 10

assert number == 20

print("Test passed.")
```

Output:

```text
AssertionError
```

Python checks:

```python
10 == 20
```

Since the condition is false, Python raises an `AssertionError`.

The final print statement is not executed.

### General syntax of an assertion

```python
assert condition, "Error message"
```

For example:

```python
number = 10

assert number == 20, "Number must be 20."
```

Output:

```text
AssertionError: Number must be 20.
```

Providing an error message makes it easier to identify why a test failed.

---

### Test 1 — Verify state initialization

#### Jupyter Notebook — Cell 13

```python
state = create_state(
    "Explain RAG.",
    max_steps=5
)

assert state["user_request"] == "Explain RAG."

assert state["current_step"] == 0

assert state["max_steps"] == 5

assert state["actions"] == []

assert state["observations"] == []

assert state["finished"] == False

assert state["final_answer"] == ""

print("Test 1 Passed: State initialized correctly.")
```

### Expected output

```text
Test 1 Passed: State initialized correctly.
```

### Line-by-line explanation

```python
state = create_state(
    "Explain RAG.",
    max_steps=5
)
```

Creates a fresh state for testing.

```python
assert state["user_request"] == "Explain RAG."
```

Verifies that the original user request was stored correctly.

```python
assert state["current_step"] == 0
```

Verifies that the current step starts at zero.

```python
assert state["max_steps"] == 5
```

Verifies that the maximum execution limit was stored correctly.

```python
assert state["actions"] == []
```

Verifies that the actions list is initially empty.

```python
assert state["observations"] == []
```

Verifies that the observations list is initially empty.

```python
assert state["finished"] == False
```

Verifies that the newly created task is not marked as completed.

```python
assert state["final_answer"] == ""
```

Verifies that the final answer is initially an empty string.

```python
print("Test 1 Passed: State initialized correctly.")
```

This statement executes only if every assertion before it passes.

---

### Test 2 — Verify action recording

#### Jupyter Notebook — Cell 14

```python
state = create_state("Explain RAG.")

add_action(state, "retrieve_documents")

assert state["actions"] == ["retrieve_documents"]

assert len(state["actions"]) == 1

assert state["current_step"] == 0

print("Test 2 Passed: Action recorded correctly.")
```

### Expected output

```text
Test 2 Passed: Action recorded correctly.
```

### Line-by-line explanation

```python
state = create_state("Explain RAG.")
```

Creates a fresh state.

```python
add_action(state, "retrieve_documents")
```

Records an action.

```python
assert state["actions"] == ["retrieve_documents"]
```

Checks whether the actions list contains exactly the expected action.

```python
assert len(state["actions"]) == 1
```

Checks whether the actions list contains exactly one element.

```python
assert state["current_step"] == 0
```

Checks that recording an action did not accidentally increase the execution counter.

This is important because the `add_action()` function should only be responsible for recording actions.

```python
print("Test 2 Passed: Action recorded correctly.")
```

Confirms that all assertions passed.

---

### Test 3 — Verify observation recording

#### Jupyter Notebook — Cell 15

```python
state = create_state("Calculate 10 + 20.")

add_action(state, "addition")

record_observation(
    state,
    "addition",
    30
)

assert len(state["observations"]) == 1

assert state["observations"][0]["step"] == 0

assert state["observations"][0]["action"] == "addition"

assert state["observations"][0]["observation"] == 30

print("Test 3 Passed: Observation recorded correctly.")
```

### Expected output

```text
Test 3 Passed: Observation recorded correctly.
```

### Line-by-line explanation

```python
state = create_state("Calculate 10 + 20.")
```

Creates the initial state.

```python
add_action(state, "addition")
```

Records the addition action.

```python
record_observation(
    state,
    "addition",
    30
)
```

Records the simulated addition result.

```python
assert len(state["observations"]) == 1
```

Verifies that exactly one observation dictionary exists.

```python
assert state["observations"][0]["step"] == 0
```

Accesses the first observation dictionary and verifies that its step is zero.

```python
assert state["observations"][0]["action"] == "addition"
```

Verifies that the correct action name was recorded.

```python
assert state["observations"][0]["observation"] == 30
```

Verifies that the correct result was recorded.

```python
print("Test 3 Passed: Observation recorded correctly.")
```

Confirms that the recorded observation matches our expectations.

---

### Test 4 — Verify step management

#### Jupyter Notebook — Cell 16

```python
state = create_state("Test step management.")

assert state["current_step"] == 0

next_step(state)

assert state["current_step"] == 1

next_step(state)

assert state["current_step"] == 2

next_step(state)

assert state["current_step"] == 3

print("Test 4 Passed: Step counter working correctly.")
```

### Expected output

```text
Test 4 Passed: Step counter working correctly.
```

### Line-by-line explanation

```python
assert state["current_step"] == 0
```

Checks the initial counter.

```python
next_step(state)
```

Increases the counter by one.

```python
assert state["current_step"] == 1
```

Verifies the updated counter.

The same process is repeated twice more.

| Operation | Expected current step | Assertion |
|---|---:|---|
| Initialize state | 0 | `== 0` |
| First `next_step()` | 1 | `== 1` |
| Second `next_step()` | 2 | `== 2` |
| Third `next_step()` | 3 | `== 3` |

If any call to `next_step()` produces an unexpected value, the corresponding assertion raises an error.

---

### Test 5 — Verify execution conditions

#### Jupyter Notebook — Cell 17

```python
state = create_state(
    "Test execution limits.",
    max_steps=2
)

assert can_continue(state) == True

next_step(state)

assert can_continue(state) == True

next_step(state)

assert can_continue(state) == False

assert state["finished"] == False

print("Test 5 Passed: Execution limit working correctly.")
```

### Expected output

```text
Test 5 Passed: Execution limit working correctly.
```

### Line-by-line explanation

```python
assert can_continue(state) == True
```

Verifies that the newly initialized agent can continue.

```python
next_step(state)
```

Increases the current step to one.

```python
assert can_continue(state) == True
```

Verifies that the agent still has execution steps available.

```python
next_step(state)
```

Increases the current step to two.

```python
assert can_continue(state) == False
```

Verifies that the execution condition becomes false when the maximum step limit is reached.

```python
assert state["finished"] == False
```

Verifies that exhausting the execution budget does not automatically mark the task as completed.

This distinction is especially important when developing production-ready agents.

---

### Test 6 — Verify successful task completion

#### Jupyter Notebook — Cell 18

```python
state = create_state("Explain Python.")

finish(
    state,
    "Python is a high-level programming language."
)

assert state["finished"] == True

assert state["final_answer"] == (
    "Python is a high-level programming language."
)

assert can_continue(state) == False

assert state["current_step"] == 0

print("Test 6 Passed: Task completion working correctly.")
```

### Expected output

```text
Test 6 Passed: Task completion working correctly.
```

### Line-by-line explanation

```python
finish(
    state,
    "Python is a high-level programming language."
)
```

Stores the final answer and marks the task as completed.

```python
assert state["finished"] == True
```

Verifies that the completion flag was updated.

```python
assert state["final_answer"] == (
    "Python is a high-level programming language."
)
```

Verifies that the correct final answer was stored.

The parentheses allow us to format the expression across multiple lines.

```python
assert can_continue(state) == False
```

Verifies that a completed task is not allowed to continue.

```python
assert state["current_step"] == 0
```

Verifies that `finish()` does not unexpectedly increase the execution counter.

---

## Combining all assertions into reusable test functions

Instead of writing every test as independent top-level code, we can place our assertions inside Python functions.

### Jupyter Notebook — Cell 19

```python
def test_create_state():

    state = create_state("Explain RAG.", max_steps=5)

    assert state["user_request"] == "Explain RAG."
    assert state["current_step"] == 0
    assert state["max_steps"] == 5
    assert state["actions"] == []
    assert state["observations"] == []
    assert state["finished"] is False
    assert state["final_answer"] == ""


def test_add_action():

    state = create_state("Explain RAG.")

    add_action(state, "retrieve_documents")

    assert state["actions"] == ["retrieve_documents"]
    assert len(state["actions"]) == 1
    assert state["current_step"] == 0


def test_record_observation():

    state = create_state("Calculate 10 + 20.")

    record_observation(state, "addition", 30)

    assert len(state["observations"]) == 1
    assert state["observations"][0]["step"] == 0
    assert state["observations"][0]["action"] == "addition"
    assert state["observations"][0]["observation"] == 30


def test_next_step():

    state = create_state("Test step management.")

    next_step(state)

    assert state["current_step"] == 1

    next_step(state)

    assert state["current_step"] == 2


def test_can_continue():

    state = create_state("Test limits.", max_steps=2)

    assert can_continue(state) is True

    next_step(state)

    assert can_continue(state) is True

    next_step(state)

    assert can_continue(state) is False
    assert state["finished"] is False


def test_finish():

    state = create_state("Explain Python.")

    finish(state, "Python is a programming language.")

    assert state["finished"] is True
    assert state["final_answer"] == "Python is a programming language."
    assert can_continue(state) is False
    assert state["current_step"] == 0
```

### Understanding the newly introduced syntax

```python
def test_create_state():
```

Defines a reusable testing function.

The assertions inside the function do not execute immediately when the function is defined.

We must call the function to execute them.

You may also notice that we have written:

```python
assert state["finished"] is False
```

instead of:

```python
assert state["finished"] == False
```

The `==` operator checks whether two values are equal.

The `is` operator checks whether two references identify the same object.

For checking the actual Boolean objects `True` and `False`, using `is True` and `is False` is a suitable way to express that we expect a Boolean value specifically.

### Execute all test functions

#### Jupyter Notebook — Cell 20

```python
test_create_state()
print("PASS: test_create_state")

test_add_action()
print("PASS: test_add_action")

test_record_observation()
print("PASS: test_record_observation")

test_next_step()
print("PASS: test_next_step")

test_can_continue()
print("PASS: test_can_continue")

test_finish()
print("PASS: test_finish")

print("\nAll 6 tests passed successfully.")
```

### Expected output

```text
PASS: test_create_state
PASS: test_add_action
PASS: test_record_observation
PASS: test_next_step
PASS: test_can_continue
PASS: test_finish

All 6 tests passed successfully.
```

These tests verify the basic behavior of all six functions in your original `state.py`.

### Additional Python logic — Automatically executing test functions using a loop

Instead of calling each testing function manually, we can store the functions inside a list and iterate over them.

#### Jupyter Notebook — Cell 21

```python
tests = [
    test_create_state,
    test_add_action,
    test_record_observation,
    test_next_step,
    test_can_continue,
    test_finish
]

passed = 0
failed = 0

for test in tests:

    try:

        test()

        passed += 1

        print("PASS:", test.__name__)

    except AssertionError:

        failed += 1

        print("FAIL:", test.__name__)


print("\nTotal Tests:", len(tests))

print("Passed:", passed)

print("Failed:", failed)
```

### Expected output

```text
PASS: test_create_state
PASS: test_add_action
PASS: test_record_observation
PASS: test_next_step
PASS: test_can_continue
PASS: test_finish

Total Tests: 6
Passed: 6
Failed: 0
```

### Line-by-line explanation

#### Store functions inside a list

```python
tests = [
    test_create_state,
    test_add_action,
    test_record_observation,
    test_next_step,
    test_can_continue,
    test_finish
]
```

This introduces another important Python concept.

Python functions are objects.

Therefore, we can store references to functions inside variables, lists, and dictionaries.

Notice that we have not written parentheses after the function names.

```python
test_create_state
```

Represents the function object.

```python
test_create_state()
```

Actually executes the function.

| Expression | Meaning |
|---|---|
| `test_create_state` | Reference to the function |
| `test_create_state()` | Execute the function |

#### Initialize the counters

```python
passed = 0
failed = 0
```

Creates two integer counters.

One counts successful tests, and the other counts failed tests.

#### Iterate over the testing functions

```python
for test in tests:
```

During the first iteration:

```python
test = test_create_state
```

During the second iteration:

```python
test = test_add_action
```

And so on.

#### Introduce exception handling

```python
try:
```

Tells Python to attempt executing the following block of code.

```python
test()
```

Executes whichever function is currently stored in the `test` variable.

During the first iteration, this is equivalent to:

```python
test_create_state()
```

#### Increase the passed counter

```python
passed += 1
```

If the testing function completes without raising an exception, this counter increases by one.

#### Display the function name

```python
print("PASS:", test.__name__)
```

The `__name__` attribute of a Python function contains the function's name as a string.

For example:

```python
print(test_create_state.__name__)
```

Output:

```text
test_create_state
```

#### Handle failed assertions

```python
except AssertionError:
```

If an assertion inside the testing function fails, Python executes this block.

```python
failed += 1
```

Increases the failed-test counter.

```python
print("FAIL:", test.__name__)
```

Displays the name of the function that failed.

Unlike our previous approach, one failed assertion does not prevent the remaining testing functions from being executed by this loop.

Other exception types are not caught by this particular implementation.

### Simple testing architecture

```text
List of testing functions
          │
          ▼
   for test in tests
          │
          ▼
       test()
          │
          ├── No AssertionError
          │          │
          │          ▼
          │     passed += 1
          │
          └── AssertionError
                     │
                     ▼
                failed += 1
          │
          ▼
   Execute the next test
          │
          ▼
   Print testing summary
```

### Agentic AI concept

Automated testing helps us verify that the components of an AI agent behave as expected before integrating actual tools and LLMs.

Later, the same idea can be extended to verify retrieval quality, tool selection, execution limits, response schemas, and RAG evaluation.

The assertions in these exercises verify deterministic Python behavior. They do not evaluate the accuracy or quality of LLM-generated answers.

---

# Phase 7 — Complete integrated practical exercise

## Build a basic simulated multi-step AI agent

Now that we have completed all 12 exercises, let's combine the Python concepts into one practical implementation.

This additional exercise will simulate a calculator agent that performs three dependent mathematical operations.

The user request is:

```text
Calculate 10 + 20, multiply the result by 2, and subtract 10.
```

Unlike our earlier hardcoded mathematical observations, we will actually perform the arithmetic using Python.

### Jupyter Notebook — Cell 22

```python
state = create_state(
    "Calculate 10 + 20, multiply the result by 2, and subtract 10.",
    max_steps=5
)

planned_actions = [
    "addition",
    "multiplication",
    "subtraction"
]

result = 0


while can_continue(state):

    index = state["current_step"]

    if index >= len(planned_actions):
        break

    action = planned_actions[index]

    add_action(state, action)

    if action == "addition":

        result = 10 + 20

    elif action == "multiplication":

        result = result * 2

    elif action == "subtraction":

        result = result - 10

    record_observation(
        state,
        action,
        result
    )

    print("Action:", action)
    print("Result:", result)
    print("--------------------")

    next_step(state)

    if state["current_step"] == len(planned_actions):

        finish(
            state,
            f"The final answer is {result}."
        )


print("\nFinal State")

pprint(state, sort_dicts=False)
```

### Expected output

```text
Action: addition
Result: 30
--------------------
Action: multiplication
Result: 60
--------------------
Action: subtraction
Result: 50
--------------------

Final State
```

Followed by:

```python
{'user_request': 'Calculate 10 + 20, multiply the result by 2, and subtract 10.',
 'current_step': 3,
 'max_steps': 5,
 'actions': ['addition', 'multiplication', 'subtraction'],
 'observations': [
     {'step': 0,
      'action': 'addition',
      'observation': 30},
     {'step': 1,
      'action': 'multiplication',
      'observation': 60},
     {'step': 2,
      'action': 'subtraction',
      'observation': 50}
 ],
 'finished': True,
 'final_answer': 'The final answer is 50.'}
```

## Understanding the new logic

```python
planned_actions = [
    "addition",
    "multiplication",
    "subtraction"
]
```

Creates a predefined sequence of actions.

```python
result = 0
```

Creates a variable for storing the result of the mathematical operations.

```python
action = planned_actions[index]
```

Selects the action corresponding to the current execution step.

### Understanding `if` and `elif`

```python
if action == "addition":

    result = 10 + 20
```

If the selected action is addition, Python executes the addition operation.

```python
elif action == "multiplication":

    result = result * 2
```

`elif` means else if.

If the previous condition is false, Python checks whether the selected action is multiplication.

The existing value of `result` is used in the calculation.

```python
elif action == "subtraction":

    result = result - 10
```

If the selected action is subtraction, Python subtracts ten from the existing result.

### Internal execution process

```text
Iteration 1 — Step 0
10 + 20 = 30
Store observation: 30
        │
        ▼ Reuse previous result
Iteration 2 — Step 1
30 × 2 = 60
Store observation: 60
        │
        ▼ Reuse previous result
Iteration 3 — Step 2
60 − 10 = 50
Store observation: 50
        │
        ▼ finish(state, final_answer)
Final answer: 50
current_step = 3 · finished = True
```

Each mathematical operation depends on the result of the previous operation.

This is an example of dependent multi-step execution.

### Understanding the f-string

```python
f"The final answer is {result}."
```

The `f` before the string indicates that it is a formatted string literal, commonly known as an f-string.

Python replaces the expression inside the curly brackets with its evaluated value.

Since:

```python
result = 50
```

The resulting string becomes:

```python
"The final answer is 50."
```

The `finish()` function stores this string inside the final state.

### Verify the complete agent execution

#### Jupyter Notebook — Cell 23

```python
assert state["current_step"] == 3

assert len(state["actions"]) == 3

assert len(state["observations"]) == 3

assert state["observations"][0]["observation"] == 30

assert state["observations"][1]["observation"] == 60

assert state["observations"][2]["observation"] == 50

assert state["finished"] is True

assert state["final_answer"] == "The final answer is 50."

assert can_continue(state) is False

print("Complete agent execution test passed.")
```

Expected output:

```text
Complete agent execution test passed.
```

You have now combined state management, conditional logic, loops, arithmetic operations, action recording, observation recording, final answer generation, and automated testing in a single practical example.

The arithmetic is real, but the action sequence is still predefined. A future agent implementation could replace the predefined sequence with a dynamic planner and replace the arithmetic conditions with actual tool calls.

---

# Phase 8 — Final learning checklist

Use this checklist to track your understanding as you execute the exercises in your Jupyter Notebook.

**State management practice**

12 exercises + 1 integrated project

0% — 0 of 13 completed

- [ ] **Exercise 1 — State initialization** — I understand how functions create and return dictionaries.
- [ ] **Exercise 2 — Dictionary access** — I can access individual values using dictionary keys.
- [ ] **Exercise 3 — Action tracking** — I understand how append() modifies an existing list.
- [ ] **Exercise 4 — Observation tracking** — I understand how to store dictionaries inside lists.
- [ ] **Exercise 5 — Step management** — I understand how current_step changes after each iteration.
- [ ] **Exercise 6 — Nested dictionary access** — I can extract values from nested dictionaries and lists.
- [ ] **Exercise 7 — For loop** — I understand how Python iterates over observations.
- [ ] **Exercise 8 — List comprehension** — I can extract, filter, and transform observation values.
- [ ] **Exercise 9 — String methods** — I understand how join() combines multiple strings.
- [ ] **Exercise 10 — Boolean logic** — I understand how can_continue() evaluates stopping conditions.
- [ ] **Exercise 11 — While loop** — I can implement a controlled execution loop.
- [ ] **Exercise 12 — Automated testing** — I can verify state behavior using assertions.
- [ ] **Bonus — Integrated agent** — I can combine all the state management functions.

All practice exercises completed. (When all 13 items are checked.)

---

# Final comparison — Core Python and Agentic AI

| Python concept | Application in Agentic AI |
|---|---|
| Dictionary | Maintaining agent state |
| List | Storing execution history |
| Nested dictionary | Recording structured tool results |
| Functions | Separating agent responsibilities |
| Default parameters | Configuring execution limits |
| Mutable objects | Updating shared state |
| `append()` | Recording actions and observations |
| List indexing | Accessing previous tool results |
| `for` loop | Processing execution history |
| List comprehension | Extracting relevant information |
| `join()` | Constructing simple final responses |
| `if` and `elif` | Conditional decision-making |
| `while` loop | Repeated agent execution |
| Boolean operators | Controlling agent continuation |
| `break` | Exiting an execution loop |
| `assert` | Testing agent behavior |
| `try` and `except` | Handling exceptions |
| Function objects | Organizing callable operations |
| f-strings | Formatting final answers |

## How these concepts relate to LangGraph

| Core Python implementation | Related LangGraph concept |
|---|---|
| `create_state()` | Initial graph state |
| State dictionary | Shared graph state |
| Python functions | Node function logic |
| `add_action()` | Updating execution history |
| `record_observation()` | Recording tool or node outputs |
| `if` and `elif` | Conditional routing logic |
| `while` loop | Cyclic graph execution |
| `can_continue()` | Continuation and termination logic |
| `finish()` | Final state update |
| Automated assertions | Testing state transitions |

These are conceptual relationships rather than exact LangGraph implementations.

---

## My learning recommendation

Considering your current learning journey in Python, MCP, RAG, LangChain, and LangGraph, I recommend paying particular attention to Exercises 6 through 11.

These exercises introduce the Python logic that you will repeatedly encounter when developing Agentic AI applications.

I would suggest practicing the following five expressions until you can write and explain them without looking at the solution.

**1. Nested dictionary access**

```python
state["observations"][-1]["observation"]
```

**2. Iterating over observations**

```python
for item in state["observations"]:

    print(item["observation"])
```

**3. Extracting observation values**

```python
results = [
    item["observation"]
    for item in state["observations"]
]
```

**4. Combining observation strings**

```python
final_answer = "\n".join(results)
```

**5. Controlling the agent execution loop**

```python
while can_continue(state):

    # Select action
    # Execute action
    # Record observation

    next_step(state)
```

The comments in the last example represent responsibilities that must be implemented in an actual agent.

All 12 exercises use your original state management functions without changing their implementation. The additional scenarios are teaching examples, and the displayed outputs are expected outputs derived from the Python logic rather than results from executing your local Jupyter Notebook.

**The ultimate objective of these 12 exercises is not simply to learn Python syntax. It is to understand how fundamental Python programming concepts work together to create the execution architecture of a stateful, multi-step AI agent before introducing advanced Agentic AI frameworks.**
