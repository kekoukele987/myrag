
from openai import OpenAI
from dotenv import load_dotenv
from pydantic import BaseModel, Field, ValidationError
import os
import json
from enum import Enum


load_dotenv()

api_key = os.getenv("DEEPSEEK_API_KEY")

if not api_key:
    raise ValueError("请先在 .env 中设置 DEEPSEEK_API_KEY")

client = OpenAI(
    api_key=api_key,
    base_url="https://api.deepseek.com"
)


# 1. 定义数据结构

class IntentType(str, Enum):
    SUMMARY = "summary"
    SEARCH = "search"
    TRANSLATE = "translate"
    CALCULATE = "calculate"
    OTHER = "other"

class UserIntent(BaseModel):
    intent: IntentType = Field(
        description="用户意图类型"
    )

    content: str = Field(
        description="用户希望执行的具体任务"
    )

    confidence: float = Field(
        ge=0,
        le=1,
        description="意图识别置信度，范围为0到1"
    )






while True:
    user_input = input("你：")

    # 1. 判断是否退出
    if user_input.lower() in ["退出", "exit"]:
        break

    # 2. 调用模型，要求返回JSON
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {
                "role": "system",
                "content": """
                你是一个信息提取助手。
                请从用户输入中提取用户意图相关信息。
                必须返回合法JSON。
                intent字段必须是以下之一: summary、search、translate、calculate、other。
                content字段是用户希望执行的具体任务。
                字段包括：
                intent、content、confidence。
                confidence 必须是 0 到 1 之间的数字。
                只返回 JSON,不要返回 Markdown 或其他解释。
                """
            },
            {
                "role": "user",
                "content": user_input
            }
        ],
        response_format={"type": "json_object"}
    )

    # 4. 获取JSON字符串
    content = response.choices[0].message.content

    print("模型原始输出：")
    print(content)


    # 5. 解析JSON
    try:
        data = json.loads(content)

        # 6. 使用Pydantic校验
        user_intent = UserIntent.model_validate(data)

        print("\n结构化数据：")
        print(user_intent)

        print("\n用户意图：", user_intent.intent)
        print("内容：", user_intent.content)
        print("置信度：", user_intent.confidence)

    except (json.JSONDecodeError, ValidationError) as e:
        print("数据解析或校验失败：", e)
