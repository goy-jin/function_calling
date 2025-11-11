import asyncio
from openai import OpenAI
import jsonsk
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 地学分析相关的工具定义（Function Calling）
tools = [
    {
        "type": "function",
        "function": {
            "name": "load_geospatial_data",
            "description": "加载地理空间数据，如降雨、地形、土地利用等",
            "parameters": {
                "type": "object",
                "properties": {
                    "dataset": {"type": "string", "description": "数据集名称，如 'precipitation', 'dem', 'landuse'"},
                    "region": {"type": "string", "description": "区域名，如 'Beijing'"},
                    "time": {"type": "string", "description": "时间段，如 '2023-07'"}
                },
                "required": ["dataset", "region"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "select_best_model",
            "description": "根据任务自动选择最佳地理建模算法",
            "parameters": {
                "type": "object",
                "properties": {
                    "task": {"type": "string", "description": "分析任务类型，如 'flood_risk_prediction'"},
                    "candidates": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "候选模型名称列表"
                    }
                },
                "required": ["task"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "run_flood_risk_analysis",
            "description": "执行洪涝风险分析任务",
            "parameters": {
                "type": "object",
                "properties": {
                    "region": {"type": "string", "description": "分析区域"},
                    "time": {"type": "string", "description": "时间段"},
                    "model": {"type": "string", "description": "使用的模型名称"}
                },
                "required": ["region", "time", "model"]
            }
        }
    }
]


# 函数实现
def load_geospatial_data(dataset, region, time=None):
    return f"已加载 {region} 的 {dataset} 数据（时间段：{time or '默认'}）"


def select_best_model(task, candidates=None):
    best = candidates[0] if candidates else "cnn_flood_model"
    return f"任务：{task}，已自动选择最佳模型为：{best}"


def run_flood_risk_analysis(region, time, model):
    return f"已使用模型 {model} 对 {region} 在 {time} 的洪涝风险进行分析，结果为空间分布图"


functions = {
    "load_geospatial_data": load_geospatial_data,
    "select_best_model": select_best_model,
    "run_flood_risk_analysis": run_flood_risk_analysis
}


# 核心逻辑
async def generate_geo_solution(client, user_input):
    messages = [{
        "role": "user",
        "content": f"你是一个熟悉地学分析的大模型助手，请理解以下问题并调用合适的工具完成自动求解：{user_input}"
    }]

    while True:
        response = await asyncio.to_thread(
            client.chat.completions.create,
            model="gpt-3.5-turbo-1106",
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )

        message = response.choices[0].message
        tool_calls = message.tool_calls

        # 🛠️ 若模型调用工具
        if tool_calls:
            for tool_call in tool_calls:
                function_name = tool_call.function.name
                function_args = eval(tool_call.function.arguments)

                if function_name in functions:
                    print(f"\n📌 已调用函数：{function_name}")
                    print(f"🧾 参数：{function_args}")

                    result = functions[function_name](**function_args)
                    print(f"✅ 返回结果：{result}")

                    # 🧠 将工具调用的结果作为 assistant 回复添加到上下文中
                    messages.append({
                        "role": "assistant",
                        "tool_calls": [tool_call]  # 👈原始调用内容
                    })
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result  # 👈返回的结果（函数执行结果）
                    })
        else:
            # 🧠 没有触发函数调用，说明模型认为流程完成，直接输出
            print(f"\n📢 模型回复：{message.content}")
            break



# 主程序
if __name__ == "__main__":
    client = OpenAI(
        api_key="",
        base_url="https://api.chatanywhere.tech/v1"
    )

    while True:
        user_input = input("提问 -> ")
        if user_input.lower() in ["退出", "exit", "quit"]:
            break
        asyncio.run(generate_geo_solution(client, user_input))
