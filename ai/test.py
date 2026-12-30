
from openai import AsyncOpenAI
import os
import asyncio
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("DEEPSEEK_API_KEY")
if not api_key:
    raise ValueError("请先在 .env 文件中设置 DEEPSEEK_API_KEY")

client = AsyncOpenAI(
    api_key=api_key,
    base_url="https://api.deepseek.com"
)

messages = [
    {"role": "system", "content": "你是一个专业的AI助手。"}
]


async def main():
    try:
        while True:
            # input() 是同步操作，这里暂时用于命令行交互
            user_input = input("你：").strip()

            if user_input.lower() in ["退出", "exit"]:
                break

            if not user_input:
                continue

            messages.append({
                "role": "user",
                "content": user_input
            })

            assistant_response = ""

            try:
                response = await client.chat.completions.create(
                    model="deepseek-chat",
                    messages=messages,
                    stream=True
                )

                async for chunk in response:
                    content = chunk.choices[0].delta.content

                    if content:
                        print(content, end="", flush=True)
                        assistant_response += content

                print("\n")

                messages.append({
                    "role": "assistant",
                    "content": assistant_response
                })

            except Exception as e:
                print(f"\n请求失败：{e}")

                # 移除本次未成功完成的用户消息
                messages.pop()

    finally:
        await client.close()


asyncio.run(main())


def calculate_average(numbers):
    """计算一组数字的平均值。"""
    if not numbers:
        return 0
    return sum(numbers) / len(numbers)