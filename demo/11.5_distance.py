# 内容：python训练
# 开发时间：2024/11/5 15:54
import mysql.connector
import asyncio
import math
from openai import OpenAI


# 初始化数据库连接
def init_db():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="123456",
        database="bj"
    )
    return conn


# 哈弗辛公式计算距离 (单位：公里)
def haversine(lon1, lat1, lon2, lat2):
    R = 6371  # 地球半径，单位：公里
    # 转换为弧度
    lon1, lat1, lon2, lat2 = map(math.radians, [lon1, lat1, lon2, lat2])
    # 经度和纬度差值
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    # 哈弗辛公式
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    # 计算距离
    distance = R * c
    return distance


# 执行 SQL 查询
def execute_query(conn, query):
    cursor = conn.cursor()
    try:
        cursor.execute(query)
        if query.strip().lower().startswith("select"):
            return cursor.fetchall()
        else:
            conn.commit()
            return None
    except mysql.connector.Error as err:
        print(f"执行 SQL 语句时出错: {err}")
        return None
    finally:
        cursor.close()


# 保存消息到数据库
def save_message(conn, role, content):
    cursor = conn.cursor()
    cursor.execute('INSERT INTO messages (role, content) VALUES (%s, %s)', (role, content))
    conn.commit()
    cursor.close()


# 生成 SQL 查询
async def generate_sql_query(client, user_input):
    prompt = f"根据以下问题生成 SQL 查询语句：{user_input}"
    response = await asyncio.to_thread(
        client.chat.completions.create,
        model="gpt-3.5-turbo",
        messages=[{'role': 'user', 'content': prompt}]
    )
    return response.choices[0].message.content


# 主函数
async def main():
    conn = init_db()
    client = OpenAI(
        api_key="",  # 填入你的 API 密钥
        base_url="https://api.chatanywhere.tech/v1"
    )

    while True:
        user_input = input("提问-》：")
        if user_input.lower() == '退出':
            break

        # 保存用户提问到数据库
        save_message(conn, 'user', user_input)

        # 生成 SQL 查询
        sql_query = await generate_sql_query(client, user_input)
        print(f"生成的 SQL 查询: {sql_query}")

        # 执行 SQL 查询
        results = execute_query(conn, sql_query)

        if results:
            # 如果问题中包含 "距离"，则计算两个地点之间的距离
            if "距离" or "多远" in user_input:
                # 假设返回的结果有两个地点的经纬度
                lon1, lat1 = results[0][7], results[0][8]
                lon2, lat2 = results[1][7], results[1][8]
                distance = haversine(lon1, lat1, lon2, lat2)
                print(f"两个地点之间的距离是：{distance:.2f} 公里")
            else:
                print("查询结果:")
                for row in results:
                    print(row)
        else:
            print("没有返回结果或执行出错。")

    conn.close()


# 运行主程序
if __name__ == '__main__':
    asyncio.run(main())
