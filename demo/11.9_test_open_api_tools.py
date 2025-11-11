# 内容：python训练
# 开发时间：2024/11/9 22:52

#import mysql.connector
import asyncio
from openai import OpenAI
import re

tools = [{
    'type': 'function',
    'function': {
        'name': 'search_something_around_position',
        'description': '获取某一个地标附近的一定距离范围内的所有地标、建筑等',
        'parameters': {
            'type': 'object',
            'properties': {
                'names': {
                    'type': 'string',
                    'description': '某地标',
                },
                'distance': {
                    'type': 'number',
                    'description': '距离，单位为米',
                },
                'direction': {
                    'type': 'string',
                    'description': '方向为东西南北以及他们的组合'
                }
            },
            'required': ['name', 'distance'],
        },
    },
},
]


def search_something_around_position(names, distance, direction=None):
    direction_string = f" {direction} 方向" if direction else ""
    ##sql语句  buffer(name、direction),返回给数据库，让其进行查找
    return f"查找 {names} 的{direction_string} {distance}m 范围内的地标建筑等"


functions = {
    'search_something_around_position': search_something_around_position,
}


async def generate_sql_query(client, user_input):
    prompt = f"你是一个善于使用工具的专家, 我现在向你提问：{user_input}"
    response = await asyncio.to_thread(
        client.chat.completions.create,
        model="gpt-3.5-turbo",
        messages=[{'role': 'user', 'content': prompt}],
        tools=tools
    )

    if len(response.choices) > 0:
        tool_call = None
        for c in response.choices:
            if c.finish_reason == 'tool_calls':
                if len(c.message.tool_calls) > 0:
                    tool_call = c.message.tool_calls[0]

        if tool_call:
            function_name = tool_call.function.name
            function_args = eval(tool_call.function.arguments)

            if function_name in functions:
                func_res = functions[function_name](**function_args)
                print("输出:",func_res)
                print("names:", function_args['names'])

# 异步调用 OpenAI API(可以删除)
async def fetch_openai_response(client, question):
    return await generate_sql_query(client, question)


# 主函数
if __name__ == '__main__':
    client = OpenAI(
        api_key="",
        base_url="https://api.chatanywhere.tech/v1"
    )

    while True:
        user_input = input("提问-》：")
        if user_input.lower() == '退出':
            break

        # 调用 API 生成 SQL 查询
        asyncio.run(generate_sql_query(client, user_input))
