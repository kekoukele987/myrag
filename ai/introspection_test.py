import inspect

type_mapping = {
    str: "string",
    int: "integer",
    float: "number",
    bool: "boolean"
}

def python_type_to_json_type(python_type):
    try:
        return type_mapping[python_type]

    except KeyError:
        raise TypeError(f"不支持的 Python 类型：{python_type}")


def calculate(a: float, b: int = 10, c: str = "hello"):
    pass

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
        "additionalProperties": False
    }
    
print(generate_parameters_schema(calculate))