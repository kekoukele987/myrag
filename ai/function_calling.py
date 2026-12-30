
from openai import OpenAI
import os
from dotenv import load_dotenv
import json

load_dotenv()

api_key = os.getenv("DEEPSEEK_API_KEY")
if not api_key:
    raise ValueError("请先在 .env 文件中设置 DEEPSEEK_API_KEY")

#加法
def add(a: float, b: float) -> float:
    return a + b

#减法
def subtract(a: float, b: float) -> float:
    return a - b

#乘法
def multiply(a: float, b: float) -> float:
    return a * b

#除法
def divide(a: float, b: float) -> float:
    if b == 0:
        raise ValueError("除数不能为零")
    return a / b

def square(a: float) -> float:
    return a ** 2

tool_functions = {
    "add": add,
    "subtract": subtract,
    "multiply": multiply,
    "divide": divide,
    "square": square
}

tools = [
    {
        "type": "function",
        "function": {
            "name": "add",
            "description": "计算两个数字相加",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {
                        "type": "number",
                        "description": "第一个数字"
                    },
                    "b": {
                        "type": "number",
                        "description": "第二个数字"
                    }
                },
                "required": ["a", "b"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "subtract",
            "description": "计算两个数字相减",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {
                        "type": "number",
                        "description": "第一个数字"
                    },
                    "b": {
                        "type": "number",
                        "description": "第二个数字"
                    }
                },
                "required": ["a", "b"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "multiply",
            "description": "计算两个数字相乘",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {
                        "type": "number",
                        "description": "第一个数字"
                    },
                    "b": {
                        "type": "number",
                        "description": "第二个数字"
                    }
                },
                "required": ["a", "b"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "divide",
            "description": "计算两个数字相除",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {
                        "type": "number",
                        "description": "第一个数字"
                    },
                    "b": {
                        "type": "number",
                        "description": "第二个数字,计算两个数字相除，第二个数字不能为零",
                    }
                },
                "required": ["a", "b"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "square",
            "description": "计算一个数字的平方",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {
                        "type": "number",
                        "description": "要计算平方的数字"
                    }
                },
                "required": ["a"],
                "additionalProperties": False
            }
        }
    }
]


client = OpenAI(
    api_key=api_key,
    base_url="https://api.deepseek.com"
)


def execute_tool_call(tool_call):
    """执行单个工具调用，并返回标准 tool 消息。"""
    # 1. 获取工具名称
    function_name = tool_call.function.name
    
    try:

        # 2. 解析工具参数
        arguments = json.loads(tool_call.function.arguments)

        print("工具名称：", function_name)
        print("工具参数：", arguments)

        # 3. 查找注册的 Python 函数
        function = tool_functions.get(function_name)

        if function is None:
            print("错误：模型请求了未注册的工具")
            result = f"错误：未注册的工具 {function_name}"
        else:
            # 4. 执行函数并捕获异常
            result = function(**arguments)

    except (ValueError, TypeError) as e:
        result = f"工具执行失败：{e}"
        
        
    # 5. 返回标准 tool 消息
    return {
        "role": "tool",
        "tool_call_id": tool_call.id,
        "content": str(result)
    }


def main():
    user_input = input("你：")

    messages = [
        {
            "role": "user",
            "content": user_input
        }
    ]

    max_rounds = 5

    for round_num in range(max_rounds):
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )

        message = response.choices[0].message

        # 没有工具调用，说明模型已经准备好最终回答
        if not message.tool_calls:
            print("最终回答：", message.content)
            break

        messages.append(message.model_dump(exclude_none=True))

        print("模型回复：", message.content)
        print("工具调用：", message.tool_calls)

        for tool_call in message.tool_calls:
            tool_message = execute_tool_call(tool_call)
            messages.append(tool_message)

    else:
        print("达到最大工具调用轮数，停止执行")


if __name__ == "__main__":
    main()