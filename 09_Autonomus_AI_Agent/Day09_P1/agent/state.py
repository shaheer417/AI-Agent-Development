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

    # print("---------------")
    # print("---------------")
    # print(f"Recording observation for action '{action}': {observation}")
    # print(f"Current step: {state['current_step']}")
    # print("---------------")
    # print("---------------")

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
    not state["finished"] # Initially->False, therefore not False = True, so it can continue
        and state["current_step"] < state["max_steps"]
    )


# Alternative beginner-friendly implementation
# def can_continue(state):

#     if state["finished"] == True:
#         return False

#     if state["current_step"] >= state["max_steps"]:
#         return False

#     return True

# This Python behavior is called short-circuit evaluation.

def finish(state, answer):
    state["final_answer"] = answer
    state["finished"] = True
