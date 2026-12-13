import asyncio

from mcp_client import *

async def main():

    client = await connect()

    tools = await discover_tools(
        client
    )

    # The connected client is passed to the discover_tools() function.
    # This helper internally executes:

    # tools = await client.list_tools()

    # The returned list is stored in the tools variable.

    print("Available Tools")

    print("----------------")

    for tool in tools:

        print(tool.name) # Understanding object attributes
        # The dot notation accesses the name attribute of the tool object.
        # It is conceptually similar to:
        
        # class Tool:
        # def __init__(self, name):
        # self.name = name

        # Creating an object:

        # tool = Tool("roll_dice")
        # print(tool.name)
        # Output
        # roll_dice
        # Your actual tool objects are supplied by the MCP library.

    result = await execute_tool(

        client,

        "roll_dice"

    )

    print("Dice Result:", result.content[0].text)

    await disconnect(
        client
    )


asyncio.run(main())



# Why this file is important
    
# Imagine your complete AI application fails.

# There could be several possible causes: the MCP server, the MCP client, model configuration, prompts, or LLM response parsing.

# By running test_client.py independently, you can verify the MCP portion without making any LLM calls.

# That is a fundamental software engineering practice called component isolation.