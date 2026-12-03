import asyncio
import io
import json
import os
import sys
from typing import cast

from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.types import TextContent, TextResourceContents, Tool
from openai import OpenAI
from openai.types.responses import FunctionToolParam, ResponseFunctionToolCall
from openai.types.responses.response_input_param import ResponseInputParam

cast(io.TextIOWrapper, sys.stdout).reconfigure(encoding="utf-8")
load_dotenv()

BASE_URL = os.environ["OPENAI_BASE_URL"]
API_KEY = os.environ["OPENAI_API_KEY"]
MODEL = os.environ["OPENAI_MODEL"]
BASE_CURRENCY = "USD"

server_params = StdioServerParameters(command="python", args=["server.py"])


def as_text(content) -> str:
    if isinstance(content, (TextContent, TextResourceContents)):
        return content.text
    return str(content)


def mcp_tool_to_openai_format(tool: Tool) -> FunctionToolParam:
    return {
        "type": "function",
        "name": tool.name,
        "description": tool.description or "",
        "parameters": tool.input_schema,
        "strict": False,
    }


async def main():
    llm = OpenAI(base_url=BASE_URL, api_key=API_KEY)

    async with (
        stdio_client(server_params) as (read, write),
        ClientSession(read, write) as session,
    ):
        await session.initialize()
        tools = [mcp_tool_to_openai_format(t) for t in (await session.list_tools()).tools]

        rates = await session.read_resource("rates://current")
        rates_context = as_text(rates.contents[0])
        print("rates://current ->")
        print(rates_context)

        prompt = await session.get_prompt("currency_report", arguments={"base_currency": BASE_CURRENCY})
        user_prompt = as_text(prompt.messages[0].content)
        print("currency_report prompt ->")
        print(user_prompt)

        instructions = f"Current exchange rates (relative to USD):\n{rates_context}"
        input_items: ResponseInputParam = [{"role": "user", "content": user_prompt}]

        response = llm.responses.create(model=MODEL, instructions=instructions, input=input_items, tools=tools)

        function_calls = [item for item in response.output if isinstance(item, ResponseFunctionToolCall)]
        if not function_calls:
            print("Direct answer:", response.output_text)
            return

        input_items = [*input_items, *cast(ResponseInputParam, [item.model_dump() for item in response.output])]
        for call in function_calls:
            args = json.loads(call.arguments)
            print(f"Model called: {call.name}({args})")
            result = await session.call_tool(call.name, arguments=args)
            input_items.append(
                {
                    "type": "function_call_output",
                    "call_id": call.call_id,
                    "output": as_text(result.content[0]),
                }
            )

        final = llm.responses.create(model=MODEL, instructions=instructions, input=input_items, tools=tools)
        print("Final answer:", final.output_text)


if __name__ == "__main__":
    asyncio.run(main())
