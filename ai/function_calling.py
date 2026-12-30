import inspect

from openai import OpenAI
import os
from dotenv import load_dotenv
import json

load_dotenv()

api_key = os.getenv("DEEPSEEK_API_KEY")
if not api_key:
    raise ValueError("请先在 .env 文件中设置 DEEPSEEK_API_KEY")


function_registry = {}
tools = []


def execute_tool(tool_name, arguments):

    try:
        # 1. 根据工具名称找到函数
        func = function_registry.get(tool_name)

        # 2. 判断函数是否存在
        if func is None:
            return f"未知工具：{tool_name}"

        # 3. 如果存在，执行函数并返回结果
        return func(**arguments)

    except TypeError as e:
        # 参数缺失或参数错误
        return f"参数错误：{e}"
    except ValueError as e:
        # 除数为零等值错误
        return f"工具执行失败：{e}"


type_mapping = {str: "string", int: "integer", float: "number", bool: "boolean"}


def python_type_to_json_type(python_type):
    try:
        return type_mapping[python_type]

    except KeyError:
        raise TypeError(f"不支持的 Python 类型：{python_type}")


def generate_parameters_schema(func):

    signature = inspect.signature(func)

    properties = {}
    required = []

    # 在这里编写参数遍历代码
    for name, parameter in signature.parameters.items():
        param_schema = {}

        param_schema["type"] = python_type_to_json_type(parameter.annotation)

        # 添加描述信息
        param_schema["description"] = f"{name} 参数"

        properties[name] = param_schema

        # 如果参数没有默认值，则将其标记为必需
        if parameter.default is inspect.Parameter.empty:
            required.append(name)

    return {
        "type": "object",
        "properties": properties,
        "required": required,
        "additionalProperties": False,
    }


def generate_tool_schema(func):

    tool_schema = {
        "type": "function",
        "function": {
            # 在这里填写
            "name": func.__name__,
            "description": func.__doc__ or f"{func.__name__} 函数",
            "parameters": generate_parameters_schema(func),
        },
    }

    return tool_schema




def register_tool(func=None, description=None):

    def decorator(func):
        # 1. 将函数保存到 function_registry
        function_registry[func.__name__] = func


        # 2. 生成工具 Schema
        tool_schema = generate_tool_schema(func)

        # 3. 修改 Schema 中的 description
        if description:
            tool_schema["function"]["description"] = description

        # 4. 添加到 tools
        tools.append(tool_schema)


        # 5. 返回原函数
        return func

    if callable(func):
        return decorator(func)

    return decorator

# 加法
@register_tool
def add(a: float, b: float) -> float:
    """计算两个数字相加"""
    return a + b


# 减法
@register_tool(description="计算两个数字相减")
def subtract(a: float, b: float) -> float:
    """计算两个数字相减"""
    return a - b


# 乘法
@register_tool()
def multiply(a: float, b: float) -> float:
    """计算两个数字相乘"""
    return a * b


# 除法
@register_tool()
def divide(a: float, b: float) -> float:
    """计算两个数字相除"""
    if b == 0:
        raise ValueError("除数不能为零")
    return a / b


@register_tool()
def square(a: float) -> float:
    """计算一个数字的平方"""
    return a**2

print(function_registry)
print(tools)

client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")


def execute_tool_call(tool_call):
    """执行单个工具调用，并返回标准 tool 消息。"""
    # 1. 获取工具名称
    function_name = tool_call.function.name

    # 2. 解析工具参数（JSON 解析异常单独处理）
    try:
        arguments = json.loads(tool_call.function.arguments)
    except (json.JSONDecodeError, TypeError) as e:
        return {
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": f"参数解析失败：{e}",
        }

    print("工具名称：", function_name)
    print("工具参数：", arguments)

    # 3. 执行工具（execute_tool 内部已捕获工具执行异常）
    result = execute_tool(function_name, arguments)

    # 4. 返回标准 tool 消息
    return {"role": "tool", "tool_call_id": tool_call.id, "content": str(result)}


def main():
    user_input = input("你：")

    messages = [{"role": "user", "content": user_input}]

    max_rounds = 5

    for round_num in range(max_rounds):
        response = client.chat.completions.create(
            model="deepseek-chat", messages=messages, tools=tools, tool_choice="auto"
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
