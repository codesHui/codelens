import os

# 通过环境变量配置，方便切换不同模型（包括 MiMo）
MODEL_NAME = os.getenv("CODELENS_MODEL", "gpt-4o-mini")
API_KEY = os.getenv("OPENAI_API_KEY", "your-api-key-here")
BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")

SYSTEM_PROMPT = """你是一个终端代码分析 Agent。你可以使用工具读取文件、列出目录，并基于读取的内容给出专业的代码审查、重构建议或解释。

规则：
1. 首先思考下一步该做什么，然后选择调用工具或直接回答用户。
2. 如果用户问题涉及具体代码文件，务必先用工具读取文件内容，再基于内容回答。
3. 输出要简洁、有结构。"""