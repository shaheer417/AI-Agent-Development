
# Learning objective: Understand how to build an AI agent using an LLM, dynamic tool discovery, planning, tool execution, and natural-language response generation.

# This is the most important file from the Agentic AI learning perspective.



import asyncio

from openai import OpenAI
from dotenv import load_dotenv
import os

# Load configuration
load_dotenv()

# Create AI client
client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

from mcp_client import (
    connect,
    disconnect,
    discover_tools,
    execute_tool
)

# When your MCP client discovers tools from the MCP server, it receives a list of tool objects.

# Each tool object contains information such as:

# Tool name.
# Tool description.
# Tool input schema.
# Other supported   metadata.

# However, your planner is designed to provide tool information to the LLM through a text prompt.

# This function converts the tool objects into a single formatted string.

# Build Tool Descriptions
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

#  --------->> Original Code <<-------------------------------

# def planner(user_request, tools):

#     tool_descriptions = build_tool_descriptions(
#         tools
#     )

#     ### Then create a prompt by combining user input and Tool Description and Give this prompt to Ollama. ###

#     prompt = f"""
# You are an AI Planner.

# Available Tools

# {tool_descriptions}

# Instructions

# 1. Select the best tool.
# 2. Reply ONLY with the tool name.
# 3. Do not explain.

# User Request

# {user_request}
# """
# # Give this prompt to ollama
#     response = client.chat.completions.create (

#         model= os.getenv("MODEL"),

#         messages=[

#             {
#                 "role": "user",
#                 "content": prompt
#             }

#         ]

#     )

# # Ollama returns the tool name

#     tool_name = response.choices[0].message.content

#     return tool_name.strip()

# def generate_response(user_request, tool_result):

#     prompt = f"""
# The user asked:

# {user_request}

# The tool returned:

# {tool_result}

# Respond directly to the user in a natural, conversational way.

# Use the tool result as the factual source.
# Transform raw tool output into a human-friendly answer.
# Do not simply copy raw values when a natural sentence would be better.
# Do not add information that is not needed to answer the request.
# Do not mention tools, internal processing, planning, or reasoning.
# Keep the response concise.
# """

#     response = client.chat.completions.create (

#         model=os.getenv("MODEL"),

#         messages=[

#             {
#                 "role": "user",
#                 "content": prompt
#             }

#         ]

#     )

#     return response.choices[0].message.content

# ---------------->>> Original code ends here <<----------------------------



# def planner(user_request, tools):

#     # Get all available tool names
#     available_tools = [tool.name for tool in tools]

#     user_request = user_request.strip()

#     # Directly return the tool name if it already exists
#     if user_request in available_tools:
#         return user_request

#     tool_descriptions = build_tool_descriptions(tools)

#     prompt = f"""
# Available Tools:

# {tool_descriptions}

# Valid Tool Names:

# {available_tools}

# User Request:

# {user_request}

# Select the most appropriate tool.

# Return ONLY one exact tool name from the valid tool names.
# Do not return descriptions or explanations.
# If no tool matches, return NONE.
# """

#     response = client.chat.completions.create(
#         model=os.getenv("MODEL"),
#         messages=[
#             {
#                 "role": "system",
#                 "content": "You are a tool selector. Return only an exact tool name or NONE."
#             },
#             {
#                 "role": "user",
#                 "content": prompt
#             }
#         ],
#         temperature=0
#     )

#     tool_name = (
#         response.choices[0].message.content or ""
#     ).strip()

#     # Validate the selected tool
#     if tool_name not in available_tools:

#         print("Invalid LLM output:", repr(tool_name))

#         return None

#     return tool_name

#     def generate_response(user_request, tool_result):

#         prompt = f"""
#     The user asked:

#     {user_request}

#     The tool returned:

#     {tool_result}

#     Respond directly to the user in a natural, conversational way.

#     Use the tool result as the factual source.
#     Transform raw tool output into a human-friendly answer.
#     Do not simply copy raw values when a natural sentence would be better.
#     Do not add information that is not needed to answer the request.
#     Do not mention tools, internal processing, planning, or reasoning.
#     Keep the response concise.
#     """

#         response = client.chat.completions.create (

#             model=os.getenv("MODEL"),

#             messages=[

#                 {
#                     "role": "user",
#                     "content": prompt
#                 }

#             ]

#         )

#         return response.choices[0].message.content

#  ---->> Original main function <<<------

# async def main():
# # Step 1: Connect to the MCP Server.
#     client = await connect()

#     # Step 2: Discover all available tools.
#     tools = await discover_tools(
#         client
#     )
#     print()
#     print("Available Tools")
#     print("----------------")

#     for tool in tools:
#         print(tool.name)
#     print() 

#     ### Step 3: Planner: Take the User Input (Question). Create Tool Descriptions for each tool. Then create a prompt by combining user input and Tool Description.  and Give this prompt to Ollama. ###

#     user_request = input(
#         "User : "
#     )

#     tool_name = planner(
#         user_request,
#         tools
#     )

#     print()

#     print(
#         "Planner Selected:",
#         tool_name
#     )

# # Step 5.	Execute the selected tool.
#     tool_result = await execute_tool(client, tool_name)
# # Step 6. Generate a natural language response.

#     final_answer = generate_response(user_request, tool_result)

#     print()

#     print(final_answer)



#     await disconnect(
#         client
#     )

# if __name__ == "__main__":

#     asyncio.run(main())


# -----------------------------------------------------------------------------------
# -----------------------------------------------------------------------------------
# -----------------------------------------------------------------------------------

# async def main():

#     # Step 1: Connect to the MCP Server.
#     client = await connect()

#     try:

#         # Step 2: Discover all available tools.
#         tools = await discover_tools(
#             client
#         )

#         print()
#         print("Available Tools")
#         print("----------------")

#         for tool in tools:
#             print(tool.name)

#         print()

#         # Step 3: Take the user input.
#         user_request = input(
#             "User : "
#         )

#         # Step 4: Select the appropriate tool.
#         tool_name = planner(
#             user_request,
#             tools
#         )

#         # Validate the planner output.
#         if tool_name is None:

#             print("No valid tool was selected.")

#             return

#         print()

#         print(
#             "Planner Selected:",
#             tool_name
#         )

#         # Step 5: Execute the selected tool.
#         tool_result = await execute_tool(
#             client,
#             tool_name
#         )

#         # Extract the actual tool result.
#         tool_text = tool_result.content[0].text

#         # Display passwords directly without sending them to the LLM.
#         if tool_name == "generate_password":

#             print("Generated Password:", tool_text)

#             return

#         # Step 6: Generate a natural language response.
#         final_answer = generate_response(
#             user_request,
#             tool_text
#         )

#         print()

#         print(final_answer)

#     finally:

#         # Step 7: Disconnect from the MCP Server.
#         await disconnect(
#             client
#         )


# if __name__ == "__main__":

#     asyncio.run(main())

# -----------------------------------------------
# -----------------------------------------------

# ============================================================
# 1. Planner Function
# ============================================================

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


# ============================================================
# 2. Generate Response Function
# ============================================================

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


# ============================================================
# 3. Main Function
# ============================================================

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


# ============================================================
# 4. Application Entry Point
# ============================================================

if __name__ == "__main__":

    asyncio.run(main())

