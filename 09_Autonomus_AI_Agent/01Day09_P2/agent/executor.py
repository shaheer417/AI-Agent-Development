from mcp_client import execute_tool
# The agent loop doesn't directly know how the MCP works. It simply asks execute_action to execute the selected action using the MCP client. The execute_action function is responsible for interacting with the MCP client and returning the observation.

async def execute_action(action, client):

    result = await execute_tool(
        client,
        action
    )

    if hasattr(result, "content"):
    

        if result.content:

            return result.content[0].text

    return str(result)
