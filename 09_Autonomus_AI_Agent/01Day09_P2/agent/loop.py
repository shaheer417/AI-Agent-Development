from state import (
    create_state,
    add_action,
    record_observation,
    next_step,
    can_continue,
    finish
)

# Python program function can take any function name as an argument. 
async def run_agent_loop(
    user_request, # variable 
    planner, # function 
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

            answer = format_answer(state) # (runner.py) formate the answer to the user request based on the state of the agent.

            finish(state, answer) # modify the state to indicate that the agent has finished processing the user request.

            break
# We execute that action.

        observation = await execute_action( #(executor.py) execute the action given by the planner function using the MCP client and return the observation.
            action, # action given by the planner function 
            client
        )

        add_action( # We add that action in state
            state,
            action
        )
#    	We remember what happened.

        record_observation( # record the state, action and observation in the observations list of the state.
            state,
            action,
            observation
        )
#	We move to the next iteration.
     

        next_step(state) # increment the current step in the state to keep track of how many actions have been taken.

    return state # finally, we return the state of the agent after it has finished processing the user request.
