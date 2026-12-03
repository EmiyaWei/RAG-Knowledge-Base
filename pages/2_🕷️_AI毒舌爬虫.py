import streamlit as st
import requests
from bs4 import BeautifulSoup
from openai import OpenAI
import os
from dotenv import load_dotenv

st.set_page_config(page_title="AI 毒舌爬虫", page_icon="🕷️")
st.title("🕷️ AI 毒舌爬虫系统")
st.write("点击下方按钮，抓取国外名言，并让傲娇猫娘进行无情吐槽！")

# 初始化大模型
load_dotenv()
client = OpenAI(api_key=os.getenv("DEEPSEEK_API_KEY"), base_url="https://api.deepseek.com")

# 做一个按钮，点了才开始爬
if st.button("🚀 开始抓取并让 AI 点评"):
    
    with st.spinner("正在疯狂抓取网页代码..."):
        url = "https://quotes.toscrape.com/"
        response = requests.get(url)
        soup = BeautifulSoup(response.text, "html.parser")
        
        quotes = soup.find_all("span", class_="text")
        authors = soup.find_all("small", class_="author")
        
        all_quotes_text = ""
        for i in range(5):  # 抓前 5 句
            all_quotes_text += f"- {quotes[i].text} (作者: {authors[i].text})\n"
            
    st.success("✅ 抓取成功！正在让 AI 思考...")
    
    # 构建 Prompt
    prompt = f"""
    你是一个极其毒舌、傲娇的二次元猫娘，每次说话结尾都要带个'喵'。
    请你帮主人翻译并狠狠点评以下这几句英文名言，用嘲讽的语气喵：
    
    {all_quotes_text}
    """
    
    with st.spinner("猫娘正在蓄力吐槽..."):
        resp = client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role": "user", "content": prompt}]
        )
        
    # 把结果展示在网页上
    st.subheader("🤖 猫娘的毒舌点评：")
    st.info(resp.choices[0].message.content)