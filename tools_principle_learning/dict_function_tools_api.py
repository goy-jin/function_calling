import asyncio
from openai import OpenAI


# 1. 定义函数
def say_hello(name):
    return f"Hello, {name}!"


# 2. 用 tools 格式定义工具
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

# 3. 创建工具字典
functions = {
    'say_hello': say_hello
}


# 4. 你可以通过 OpenAI 的 API 创建请求
async def generate_response(client, user_input):
    # 假设用户输入是“请问候 Tom”
    messages = [{
        'role': 'user',
        'content': user_input
    }]

    # 请求模型处理，并使用工具
    response = await asyncio.to_thread(
        client.chat.completions.create,
        model="gpt-3.5-turbo",  # 你可以根据需求选择不同的模型
        messages=messages,
        tools=tools  # 这里传入定义的工具
    )

    # 获取模型的工具调用
    if len(response.choices) > 0:
        tool_call = None
        for c in response.choices:
            if c.finish_reason == 'tool_calls':
                if len(c.message.tool_calls) > 0:
                    tool_call = c.message.tool_calls[0]

        if tool_call:
            function_name = tool_call.function.name
            function_args = eval(tool_call.function.arguments)  # 将参数从字符串转换为字典

            # 从字典中找到函数并执行
            result = functions[function_name](**function_args)
            return result


# 5. 主程序
async def main():
    client = OpenAI(
        api_key="",
        base_url="https://api.chatanywhere.tech/v1"
    )

    user_input = "请问候 Tom"  # 模拟用户输入
    result = await generate_response(client, user_input)
    print(result)


# 6. 启动异步程序
if __name__ == "__main__":
    asyncio.run(main())
