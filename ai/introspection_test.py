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
    """执行计算"""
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
    
# print(generate_parameters_schema(calculate))

def generate_tool_schema(func):

    tool_schema = {
        "type": "function",
        "function": {
            # 在这里填写
            "name": func.__name__,
            "description": func.__doc__ or f"{func.__name__} 函数",
            "parameters": generate_parameters_schema(func)
        }
    }

    return tool_schema

# print(generate_tool_schema(calculate))

#加法
def add(a: float, b: float) -> float:
    """计算两个数字相加"""
    return a + b

#减法
def subtract(a: float, b: float) -> float:
    """计算两个数字相减"""
    return a - b

#乘法
def multiply(a: float, b: float) -> float:
    """计算两个数字相乘"""
    return a * b

#除法
def divide(a: float, b: float) -> float:
    """计算两个数字相除"""
    if b == 0:
        raise ValueError("除数不能为零")
    return a / b

functions = [add, subtract, multiply, divide]

tools = [
    generate_tool_schema(func)
    for func in functions
    
]

# print(tools)

function_registry = {}
tools = []


def register_tool(func):

    function_registry[func.__name__] = func
    tools.append(generate_tool_schema(func))

register_tool(add)
register_tool(subtract)
register_tool(multiply)
register_tool(divide)



func = function_registry["divide"]

result = func(a=100, b=5)

# print(result)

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
        
        

result = execute_tool("divide", {"a": 100, "b": 5})
print(result)  # 20.0

result = execute_tool("unknown", {"a": 100, "b": 5})
print(result)  # 未知工具：unknown

# 参数缺失：捕获 TypeError
result = execute_tool("divide", {"a": 100})
print(result)  # 参数错误：divide() missing 1 required positional argument: 'b'

# 除数为零：捕获 ValueError
result = execute_tool("divide", {"a": 100, "b": 0})
print(result)  # 工具执行失败：除数不能为零