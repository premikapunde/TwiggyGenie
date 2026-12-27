
import asyncio
import json
import ollama
from mcp import Client

OLLAMA_MODEL = "qwen2.5:3b"
MCP_URL = "http://127.0.0.1:8002/mcp"


async def run_agent(message: str):
    async with Client(MCP_URL) as client:

        # Get available MCP tools
        tool_result = await client.list_tools()

        tools = []
        for tool in tool_result.tools:
            tools.append({
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description or "",
                    "parameters": tool.input_schema
                }
            })

        # Ask Ollama to choose a tool
        response = ollama.chat(
            model=OLLAMA_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are Twiggy Genie, a food ordering assistant. "
                        "Use available tools when needed. "
                        "Never place or cancel an order without explicit "
                        "user confirmation."
                    )
                },
                {"role": "user", "content": message}
            ],
            tools=tools
        )

        print("OLLAMA RAW RESPONSE:", response)
        assistant_message = response["message"]
        results = []

        # Execute selected MCP tools
              # Execute selected MCP tools
        allowed_tools = {
            "search_restaurants",
            "get_menu"
        }

        for call in assistant_message.get("tool_calls", []):
            name = call["function"]["name"]
            arguments = call["function"].get("arguments", {})

            if name not in allowed_tools:
                results.append({
                    "tool": name,
                    "result": "Blocked: tool not enabled for initial testing."
                })
                continue

            result = await client.call_tool(
                name=name,
                arguments=arguments
            )

            results.append({
                "tool": name,
                "result": result.model_dump(mode="json")
            })
            if results:
                follow_up = ollama.chat(
                model=OLLAMA_MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": "You are Twiggy Genie. Explain the tool results simply to the customer."
                    },
                    {
                        "role": "user",
                        "content": (
                            f"Customer request: {message}\n"
                            f"Tool results: {json.dumps(results, ensure_ascii=False)}"
                        )
                    }
                ]
            )

            return {
                "message": follow_up["message"]["content"],
                "tool_results": results
            }

        if results:
            return {
                "message": assistant_message.get("content", ""),
                "tool_results": results
            }

        return {
            "message": assistant_message.get("content", ""),
            "tool_results": []
        }


if __name__ == "__main__":
    user_message = input("You: ")
    result = asyncio.run(run_agent(user_message))
    print(json.dumps(result, indent=2, ensure_ascii=False))
