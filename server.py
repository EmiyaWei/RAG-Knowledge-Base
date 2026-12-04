from fastapi import FastAPI
from pydantic import BaseModel
import os
from openai import OpenAI
from dotenv import load_dotenv
# 👇 导入你之前写好的超级 Agent 类！
from agent_class import MyAgent 

load_dotenv()
app = FastAPI()

# 初始化你的大模型客户端（为了读取 Key）
client = OpenAI(api_key=os.getenv("DEEPSEEK_API_KEY"), base_url="https://api.deepseek.com")

# 1. 定义聊天接口的请求格式
class ChatRequest(BaseModel):
    question: str

# 2. 测试接口（保留之前的）
@app.get("/")
def read_root():
    return {"message": "欢迎来到 EmiyaWei 的 AI 服务器！"}

# 3. 👇 核心：把之前的 Agent 封装成 API
@app.post("/api/chat")
def chat_with_agent(request: ChatRequest):
    try:
        # 每次请求进来，造一个全新的猫娘机器人（或者存在全局也可以）
        agent = MyAgent(name="API专属猫娘")
        
        # 调用你写的 run 方法（它内部会自动去调度天气、查文档等工具）
        answer = agent.run(request.question)
        
        # 返回标准的 JSON 格式
        return {
            "code": 200,
            "question": request.question,
            "answer": answer
        }
    except Exception as e:
        return {"code": 500, "error": str(e)}