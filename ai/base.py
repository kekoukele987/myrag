
import os
from dotenv import load_dotenv
from openai import AsyncOpenAI
import asyncio


load_dotenv()

api_key = os.getenv("DEEPSEEK_API_KEY")
if not api_key:
    raise ValueError("请先在 .env 文件中设置 DEEPSEEK_API_KEY")

client = AsyncOpenAI(
    api_key=api_key,
    base_url="https://api.deepseek.com"
)



async def main():
    response = await client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "user", "content": "解释一下什么是 Agent"}
        ]
    )

    print(response.choices[0].message.content)

    await client.close()

asyncio.run(main())




    

