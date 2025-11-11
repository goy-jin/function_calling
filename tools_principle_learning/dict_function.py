# 1. 定义函数
def say_hello(name):
    return f"Hello, {name}!"

# 2. 把函数放进字典
functions = {
    "say_hello": say_hello
}

# 3. 准备参数
args = {
    "name": "Tom"
}

# 4. 从字典中取出函数并调用（关键一步！）
result = functions["say_hello"](**args)

# 5. 打印结果
print(result)
