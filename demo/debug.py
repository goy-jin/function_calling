# 内容：python训练
# 开发时间：2024/12/28 18:30
import asyncio
from openai import OpenAI

# 定义工具
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_address_details",
            "description": "查询某个具体地点的地址信息",
            "parameters": {
                "type": "object",
                "properties": {
                    "country": {
                        "type": "string",
                        "description": "国家名称"
                    },
                    "province": {
                        "type": "string",
                        "description": "省份或直辖市名称"
                    },
                    "city": {
                        "type": "string",
                        "description": "城市名称"
                    },
                    "district": {
                        "type": "string",
                        "description": "区县名称"
                    },
                    "street": {
                        "type": "string",
                        "description": "街道名称"
                    },
                    "house_number": {
                        "type": "string",
                        "description": "门牌号"
                    },
                    "destination": {
                        "type": "string",
                        "description": "具体的目的地名称"
                    }
                },
                "required": ["province", "city", "district", "street", "house_number", "destination"]
            }
        }
    }
]
# 定义工具函数
def get_address_details(city=None, district=None, street=None, house_number=None, destination=None, country=None,province=None,):
    country = country if country else "中国"
    return [
        {"国家": country},
        {"省份/直辖市": province},
        {"城市": city},
        {"区县": district},
        {"街道": street},
        {"门牌号": house_number},
        {"目的地": destination}
    ]


functions = {
    'get_address_details': get_address_details,
}
# 生成异步 SQL 查询
async def generate_sql_query(client, user_input):
    prompt = f"你是一个善于使用工具的专家, 我现在向你提问：{user_input}"
    response = await asyncio.to_thread(
        client.chat.completions.create,
        model="gpt-3.5-turbo",
        messages=[{'role': 'user', 'content': prompt}],
        tools=tools
    )
    if len(response.choices) > 0:
        #输出response.choices
        print("response.choices:",response.choices)
        tool_call = None
        for c in response.choices:
            if c.finish_reason == 'tool_calls':
                #输出tool_calls
                print("tool_calls:",c.message.tool_calls)
                if len(c.message.tool_calls) > 0:
                    tool_call = c.message.tool_calls[0]
                    # b= c.message.tool_calls[1]  #超出范围
                    # print("b:", b)
                    #输出tool_call
                    print("tool_call:", tool_call)



        if tool_call:
            function_name = tool_call.function.name
            function_args = eval(tool_call.function.arguments)
            print("functions:",functions)
            print("functions[function_name]:",functions[function_name])
            # print("function_name:",function_name)
            # print("function_args:",function_args)
            if function_name in functions:
                func_res = functions[function_name](**function_args)
                print("输出：",func_res)

# 异步调用OpenAI API (可以删除)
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
        # 调用API生成SQL查询
        asyncio.run(generate_sql_query(client, user_input))
