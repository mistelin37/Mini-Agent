import json
import ollama
import time
from pydantic import BaseModel
from enum import Enum
import re
import subprocess
import os

class AnalystResponse(BaseModel):
    script_name: str
    user_require: str

def analyst(require):
    prompt = """
    你是一个产品经理。用户提供了一个.py脚本生成需求，你需要分析
    
    - name字段：建议脚本名称，要求具有可读性，表达脚本大致意思
    - require字段：重述需求，使得语言规范，没有歧义，可以直接被程序员理解。

    用户输入：{user_input}
    """

    print("正在分析需求...")

    start_time = time.time()
    response = ollama.generate(
        model="deepseek-r1:7b",
        prompt=prompt.format(user_input=require),   
        format=AnalystResponse.model_json_schema(),
        options={
            "num_predict": -1,
            "temperature": 0.7,

        },
        think=True
    )
    end_time = time.time()
    print(f"推理耗时: {end_time - start_time:.4f} 秒")

    return json.loads(response.response)

def coder(require, name):
    prompt = """
    你是一个程序员。产品经理提供了一个.py脚本生成需求，你需要给出可直接运行的代码
    
    - 仅仅输出完整的代码，要求代码可以直接被运行
    - 不要对代码进行任何说明s

    用户输入：{user_input}
    """

    print("正在书写代码...")

    start_time = time.time()
    response = ollama.generate(
        model="qwen2.5-coder:7b-instruct-q4_0",
        prompt=prompt.format(user_input=require),   
        options={
            "num_predict": -1,
            "temperature": 0,

        },
    )
    end_time = time.time()

    print(f"推理耗时: {end_time - start_time:.4f} 秒")

    print("执行代码中...")

    res = re.sub(r'^ ```(?:python)?\s*\n?', '', response.response)
    res = re.sub(r'^```(?:python)?\s*\n?', '', res)
    res = re.sub(r'\s*```$', '', res)

    current_dir = os.path.dirname(os.path.abspath(__file__))
    target_script = os.path.join(current_dir, "..", "test", name)
    target_script = os.path.normpath(target_script)

    with open(target_script , "w", encoding="utf-8") as f:
        f.write(res)
    
    subprocess.run(
        ["python", target_script],
        cwd=os.path.dirname(os.path.abspath(target_script)),
        capture_output=True,
        text=True
    )
    
#    os.remove(target_script)


    print("执行完毕。")


res=analyst(input())
coder(res["user_require"],res["script_name"])