"""
Пример клиента для тестирования streaming API
"""
import httpx
import asyncio
import json


async def test_inference():
    """Test the inference endpoint with streaming"""

    url = "http://localhost:8000/inference"

    request_data = {
        "user_input": "Explain quantum computing in simple terms",
        "reasoning_effort": "medium",
    }

    async with httpx.AsyncClient(timeout=300.0) as client:
        async with client.stream("POST", url, json=request_data) as response:
            print("Connected to stream...\n")

            reasoning_printed = False
            content_printed = False

            async for line in response.aiter_lines():
                if line.startswith("data: "):
                    data_str = line[6:]  # Remove "data: " prefix
                    try:
                        data = json.loads(data_str)

                        if data["type"] == "reasoning":
                            if not reasoning_printed:
                                print("[REASONING]:", end="", flush=True)
                                reasoning_printed = True
                            print(data["content"], end="", flush=True)

                        elif data["type"] == "content":
                            if not content_printed:
                                print("\n\n[CONTENT]:", end="", flush=True)
                                content_printed = True
                            print(data["content"], end="", flush=True)

                    except json.JSONDecodeError:
                        continue

            print("\n\nStream completed!")


if __name__ == "__main__":
    asyncio.run(test_inference())
