import asyncio
from openai import OpenAI

dataset_tables = ["precipitation", "landslide"]

task_tables = ["flood_risk_prediction", "landslide_prediction"]

model_tables = {
    "flood_risk_prediction": "cnn_flood_model",
    "landslide_prediction": "landslide_svm_model"
}

# --- 工具函数定义 ---
tools = [
    {
        "type": "function",
        "function": {
            "name": "load_geospatial_data",
            "description": "加载地理空间数据，如降水量、DEM 等",
            "parameters": {
                "type": "object",
                "properties": {
                    "dataset": {"type": "string", "description": f"数据集名称，如 {dataset_tables}"},
                    "region": {"type": "string", "description": "区域名称，如 'Beijing'"},
                    "time": {"type": "string", "description": "时间范围，如 '2023-07'"},
                },
                "required": ["dataset", "region", "time"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "select_best_model",
            "description": "根据任务类型选择最合适的模型",
            "parameters": {
                "type": "object",
                "properties": {
                    "task": {"type": "string", "description": f"任务类型，例如 {task_tables}"},
                },
                "required": ["task"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "predict_landslide_risk",
            "description": "执行滑坡风险预测",
            "parameters": {
                "type": "object",
                "properties": {
                    "model_name": {"type": "string", "description": "模型名称"},
                    "input_data": {"type": "string", "description": "输入数据，如降雨、地形数据等"},
                },
                "required": ["model_name", "input_data"],
            },
        },
    },

    {
        "type": "function",
        "function": {
            "name": "predict_flood_risk",
            "description": "执行洪涝风险预测",
            "parameters": {
                "type": "object",
                "properties": {
                    "model_name": {"type": "string", "description": "模型名称"},
                    "input_data": {"type": "string", "description": "输入数据，如降水数据或路径"},
                },
                "required": ["model_name", "input_data"],
            },
        },
    },
]

# --- 工具函数实现逻辑（模拟） ---
def load_geospatial_data(dataset, region, time):
    return f"已加载 {region} 的 {dataset} 数据（时间段：{time}）"

def select_best_model(task):
    model_name = model_tables.get(task, "default_model")
    return f"任务：{task}，已自动选择最佳模型为：{model_name}"


def predict_flood_risk(model_name, input_data):
    return f"模型 {model_name} 已成功预测洪涝风险区域，基于输入数据：{input_data}"

def predict_landslide_risk(model_name, input_data):
    return f"模型 {model_name} 已成功预测滑坡风险区域，基于输入数据：{input_data}"

functions = {
    "load_geospatial_data": load_geospatial_data,
    "select_best_model": select_best_model,
    "predict_flood_risk": predict_flood_risk,
    "predict_landslide_risk": predict_landslide_risk,
}



# --- 多轮调用的主函数逻辑 ---
async def generate_geo_solution(client, user_input):
    messages = [{
        "role": "user",
        "content": f"请分析并解决以下地学问题：{user_input}"
    }]

    while True:
        response = await asyncio.to_thread(
            client.chat.completions.create,
            model="gpt-3.5-turbo",
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )

        message = response.choices[0].message
        tool_calls = message.tool_calls

        # 如果触发了函数调用
        if tool_calls:
            for tool_call in tool_calls:
                function_name = tool_call.function.name
                function_args = eval(tool_call.function.arguments)

                if function_name in functions:
                    print(f" 已调用函数：{function_name}")
                    print(f" 参数：{function_args}")
                    result = functions[function_name](**function_args)
                    print(f" 返回结果：{result}")

                    # 模型上下文更新
                    messages.append({
                        "role": "assistant",
                        "tool_calls": [tool_call]
                    })
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result
                    })
        else:
            # 无函数调用，模型任务已完成
            print(f" 模型回复：{message.content}")
            break


# --- 主程序入口 ---
if __name__ == '__main__':
    client = OpenAI(
        api_key="",
        base_url="https://api.chatanywhere.tech/v1"
    )

    while True:
        user_input = input("\n提问 -> ")
        if user_input.lower() in ['exit', 'quit', '退出']:
            break
        asyncio.run(generate_geo_solution(client, user_input))
