import streamlit as st
from openai import OpenAI
import os
from dotenv import load_dotenv
import json
from database import get_chroma_client, process_and_store_files
# 👇 导入你的超级机器人
from agent_class import MyAgent 
import requests

st.set_page_config(page_title="EmiyaWei的 AI 帝国", page_icon="👑", layout="wide")
st.title("👑 欢迎来到 EmiyaWei 的 AI 超级系统")
st.write("请点击左侧边栏，探索不同的 AI 工具！")
st.markdown("""
- 💬 **智能聊天 Agent**：在下方直接与傲娇猫娘对话。
- 📊 **数据大屏**：在左侧菜单点击进入，上传 Excel 体验智能分析。
""")
load_dotenv()

# ==========================================
# 1. 初始化机器人与仓库
# ==========================================
@st.cache_resource
def init_chroma():
    return get_chroma_client()

chroma_client = init_chroma()

if "my_agent" not in st.session_state:
    st.session_state.my_agent = MyAgent(name="曹江韦的网页机器人")
    
agent = st.session_state.my_agent

# ==========================================
# 2. 左侧边栏：知识库管理
# ==========================================
with st.sidebar:
    st.title("大肥鱼的超级AI人民共和国")
    
    # 升级支持 xlsx
    uploaded_files = st.file_uploader("上传文档 (支持 TXT, PDF, XLSX)", type=["txt", "pdf", "xlsx"], accept_multiple_files=True)
    
    if uploaded_files:
        # 👇 这一段处理 Excel 云端保存，注意缩进完全对齐
        for file in uploaded_files:
            if file.name.endswith(".xlsx"):
                with open(file.name, "wb") as f:
                    f.write(file.getbuffer())
                st.success(f"✅ Excel 文件 {file.name} 已上传到云端！")

        if st.button("📥 解析并存入新文档"):
            with st.spinner("正在解析文档..."):
                process_and_store_files(agent.chroma_client, uploaded_files)
                st.success("✅ 文档已存入大脑！")
                st.rerun() 
    
    st.divider()
    
    if st.button("🧹 清空所有文档和对话", use_container_width=True):
        try:
            agent.chroma_client.delete_collection(name="my_knowledge_base")
        except Exception:
            pass
        st.session_state.messages = []
        st.rerun()

# ==========================================
# 3. 主界面：聊天
# ==========================================
st.title("🤖 模块化 Agent 智能路由 (流式版)")
st.caption("底层使用面向对象封装的 MyAgent，支持打字机输出")

# 渲染历史聊天记录
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    if msg["role"] != "system":
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

user_input = st.chat_input("输入问题，看看 AI 会用什么工具...")

# 👇👇👇 【第二步修改的地方就在这下面！】 👇👇👇
if user_input:
    with st.chat_message("user"):
        st.markdown(user_input)
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    with st.chat_message("assistant"):
        with st.spinner("正在呼叫后端 AI 服务器..."):
            # 👇 核心魔法：不直接调 AI 了，而是向后端发请求！
            try:
                # 你的后端地址
                backend_url = "http://127.0.0.1:8000/api/chat"
                payload = {"question": user_input}
                
                # 发送 POST 请求给 FastAPI
                response = requests.post(backend_url, json=payload)
                
                if response.status_code == 200:
                    data = response.json()
                    ai_reply = data["answer"]
                else:
                    ai_reply = f"后端服务器报错了，状态码：{response.status_code}"
            except Exception as e:
                ai_reply = f"连接后端失败，请确认 server.py 是否启动。错误：{e}"
                
            st.markdown(ai_reply)
            
    st.session_state.messages.append({"role": "assistant", "content": ai_reply})