# --- 1. 定义函数 ---
def say_hello(name):
    return f"Hello, {name}!"

# --- 2. 用 tools 格式定义工具 ---
tools = [{
    'type': 'function',
    'function': {
        'name': 'say_hello',
        'description': '返回一条问候信息',
        'parameters': {
            'type': 'object',
            'properties': {
                'name': {
                    'type': 'string',
                    'description': '要问候的名字'
                }
            },
            'required': ['name'],
        },
    },
}]

# --- 3. 模拟用户输入 ---
user_input = "请问候 Tom"

# --- 4. 模拟模型从用户输入中解析信息，并选择对应的函数 ---
# 假设模型根据用户输入选择了 say_hello 函数，并提取了参数 "Tom"
function_name = 'say_hello'
function_args = {
    'name': 'Tom'
}

# --- 5. 创建工具字典并执行 ---
functions = {
    'say_hello': say_hello
}

# --- 6. 从字典中取出函数并调用 ---
result = functions[function_name](**function_args)

# --- 7. 打印结果 ---
print(result)  # 输出: Hello, Tom!
