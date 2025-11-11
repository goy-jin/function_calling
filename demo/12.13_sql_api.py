# 内容：python训练
# 开发时间：2024/12/13 19:15
import asyncio
from openai import OpenAI

# 定义工具
tools = [
    {
        'type': 'function',
        'function': {
            'name': 'search_something_around_position',
            'description': '获取某地标附近的一定距离范围内的所有地标、建筑等',
            'parameters': {
                'type': 'object',
                'properties': {
                    'location': {
                        'type': 'string',
                        'description': '某地标'
                    },
                    'distance': {
                        'type': 'number',
                        'description': '距离，单位为米'
                    },
                    'direction': {
                        'type': 'string',
                        'description': '方向为东西南北以及他们的组合'
                    },
                    'destination': {
                        'type': 'string',
                        'description': '目标地点'
                    }
                },
                'required': ['name', 'distance', 'destination']  # 目的地必须提供
            }
        }
    }
]

# 定义工具函数
def search_something_around_position(location, distance, direction=None, destination=None):
    direction_string = f"{direction}方向" if direction else ""
    return f"查找 {location} 的{direction_string} {distance}m 范围内的{destination}等"

# 工具函数映射
functions = {
    'search_something_around_position': search_something_around_position,
}

# 生成异步 SQL 查询
async def generate_sql_query(client, user_input):
    prompt = f"你是一个善于使用工具的专家,我现在向你提问：{user_input}"
    response = await asyncio.to_thread(client.chat.completions.create, model="gpt-3.5-turbo", messages=[{'role': 'user', 'content': prompt}], tools=tools)
    if len(response.choices) > 0:
        tool_call = None
        for c in response.choices:
            if c.finish_reason == 'tool_calls':
                if len(c.message.tool_calls) > 0:
                    tool_call = c.message.tool_calls[0]
        if tool_call:
            function_name = tool_call.function.name
            import json
            function_args = json.loads(tool_call.function.arguments)
            if function_name in functions:
                func_res = functions[function_name](**function_args)
                print(func_res)

# 异步调用OpenAI API (可以删除)
async def fetch_openai_response(client, question):
    return await generate_sql_query(client, question)

# 主函数
if __name__ == '__main__':
    client = OpenAI(api_key="", base_url="https://api.chatanywhere.tech/v1")
    while True:
        user_input = input("提问-》：")
        if user_input.lower() == '退出':
            break
        # 调用API生成SQL查询
        asyncio.run(generate_sql_query(client, user_input))
