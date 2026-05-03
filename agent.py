import json
import os
from openai import OpenAI
from config import MODEL_NAME, API_KEY, BASE_URL, SYSTEM_PROMPT

# 工具定义（对齐 OpenAI function calling 规范）
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "读取指定文件的内容",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "文件的相对或绝对路径"
                    }
                },
                "required": ["file_path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_directory",
            "description": "列出指定目录下的所有文件和子文件夹",
            "parameters": {
                "type": "object",
                "properties": {
                    "dir_path": {
                        "type": "string",
                        "description": "目录路径，默认为当前目录 '.'"
                    }
                },
                "required": ["dir_path"]
            }
        }
    }
]

def execute_tool(name, args):
    """实际执行工具调用，返回结果字符串"""
    if name == "read_file":
        path = args.get("file_path")
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            return f"文件 {path} 内容：\n{content}"
        except Exception as e:
            return f"读取失败：{str(e)}"
    elif name == "list_directory":
        path = args.get("dir_path", ".")
        try:
            entries = os.listdir(path)
            return f"目录 {path} 下的内容：\n" + "\n".join(entries)
        except Exception as e:
            return f"列出失败：{str(e)}"
    else:
        return f"未知工具：{name}"

def run_agent(user_message, max_steps=5):
    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_message}
    ]

    step = 0
    while step < max_steps:
        step += 1
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
            temperature=0.2
        )
        msg = response.choices[0].message

        # 如果没有工具调用，则认为Agent给出了最终答案
        if not msg.tool_calls:
            print("\n💡 Agent 最终回复：")
            print(msg.content)
            break

        # 有工具调用：追加到消息，执行后继续循环
        messages.append(msg)
        for tool_call in msg.tool_calls:
            tool_name = tool_call.function.name
            args = json.loads(tool_call.function.arguments)
            result = execute_tool(tool_name, args)
            print(f"🔧 调用工具：{tool_name}({args})")
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result
            })
    else:
        print("⚠️ 达到最大步数限制，Agent 未给出最终回复。")

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("使用方法: python agent.py '帮我审查 app.py 这个文件'")
        sys.exit(1)
    query = " ".join(sys.argv[1:])
    run_agent(query)