# 内容：python训练
# 开发时间：2025/1/4 23:33
from package.tools import search_something_around_position
import asyncio
import re



async def main():
    # 用户输入
    user_input = input("提问-》：")
    # 解析输入
    match = re.match(r"(.*)的([东南西北]+)(\d+)米方位内有什么(.*)", user_input)
    if match:
        names = match.group(1)
        direction = match.group(2)
        distance = int(match.group(3))
        query = match.group(4)

        # 调用函数并输出结果
        result = search_something_around_position(names, distance, direction)
        print(result)
