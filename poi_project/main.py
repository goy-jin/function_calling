# 内容：python训练
# 开发时间：2024/12/31 14:13
# main.py
from package.tools import fetch_openai_response
import asyncio
from openai import OpenAI



async def main():
    # 用户输入
    client = OpenAI(
        api_key="",
        base_url="https://api.chatanywhere.tech/v1"
    )
    user_input = input("提问-》：")
    result = await fetch_openai_response(client, user_input)
    print(result)




# 运行异步主函数
if __name__ == '__main__':
    asyncio.run(main())
