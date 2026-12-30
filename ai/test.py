
import inspect

from openai import AsyncOpenAI
import os
import asyncio
from dotenv import load_dotenv

from typing import get_origin, get_args
import types
from typing import Union

type_mapping = {
    str: "string",
    int: "integer",
    float: "number",
    bool: "boolean",
    list: "array",
    dict: "object",
    type(None): "null"
}


def python_type_to_json_type(python_type):

    origin = get_origin(python_type)

    if origin is not None:
        python_type = origin

    # TODO：通过 type_mapping 获取对应的 JSON 类型
    try:
        return type_mapping[python_type]
    except KeyError:
        raise TypeError(f"不支持的 Python 类型：{python_type}")





def python_type_to_json_schema(python_type):

    # 第一步：获取 origin
    origin = get_origin(python_type)
    

    # 第二步：判断是否为 list
    if origin is list:
        # 获取元素类型
        args = get_args(python_type)
        if args:
            item_type = args[0]
            return {
                "type": "array",
                "items": python_type_to_json_schema(item_type)
            }

    if origin is dict:
        args = get_args(python_type)

        # args[0] 是 key 类型
        # args[1] 是 value 类型
        if len(args) == 2:
            key_type = args[0]
            value_type = args[1]
            return {
                "type": "object",
                "additionalProperties": python_type_to_json_schema(value_type)
            }


    if origin is Union or origin is types.UnionType:
        args = get_args(python_type)
        if args:
            return {
                "anyOf": [python_type_to_json_schema(arg) for arg in args]
            }
            
            
    if python_type in type_mapping:
        return {"type": type_mapping[python_type]}
    
    
    raise TypeError(f"不支持的 Python 类型：{python_type}")
    


print(python_type_to_json_schema(int | None))

print(python_type_to_json_schema(str | None))

print(python_type_to_json_schema(int | str))


def get_required_parameters(func):
    #使用 inspect.signature(func) 获取函数签名。
    signature = inspect.signature(func)
    
    #遍历所有参数。
    required_params = []
    for name, parameter in signature.parameters.items():
        #如果参数没有默认值，则将其标记为必需。
        if parameter.default is inspect.Parameter.empty:
            required_params.append(name)
            
    return required_params

def search(
    keyword: str,
    limit: int = 10,
    category: str | None = None,
    tags: list[str] = []
):
    pass

print(get_required_parameters(search))

def function_to_tool_schema(func):
    # 1. 获取函数名称
    name = func.__name__

    # 2. 获取函数文档字符串
    description = (func.__doc__ or "").strip() or f"{name} 函数"

    # 3. 获取函数所有参数
    signature = inspect.signature(func)
    parameters = signature.parameters

    # 4/5. 获取每个参数的类型注解，并转换为 JSON Schema
    properties = {}
    for param_name, param in parameters.items():
        properties[param_name] = python_type_to_json_schema(param.annotation)

    # 6. 获取必填参数
    required = get_required_parameters(func)

    # 7. 组装成 DeepSeek 要求的 JSON 结构
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required,
            },
        },
    }


import json
print(json.dumps(function_to_tool_schema(search), ensure_ascii=False, indent=2))