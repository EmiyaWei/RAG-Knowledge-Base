import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os
from openai import OpenAI
from dotenv import load_dotenv

st.set_page_config(page_title="AI 智能数据大屏", page_icon="📊", layout="wide")
st.title("📊 AI 智能薪水分析系统")
st.write("上传 Excel，AI 将为你生成图表并给出毒舌点评！")

# 1. 初始化大模型
load_dotenv()
client = OpenAI(api_key=os.getenv("DEEPSEEK_API_KEY"), base_url="https://api.deepseek.com")

# 解决中文乱码
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

uploaded_file = st.file_uploader("请上传 Excel 文件 (.xlsx)", type=["xlsx"])

if uploaded_file is not None:
    df = pd.read_excel(uploaded_file)
    
    # ==========================================
    # 1. 👇 炫酷指标卡（大厂数据大屏必备）
    # ==========================================
    st.subheader("📌 核心数据总览")
    # 把页面分成 3 列，放三个卡片
    m1, m2, m3 = st.columns(3)
    
    # 计算总人数、平均工资、最高工资
    total_people = len(df)
    avg_salary = df["工资"].mean()
    max_salary = df["工资"].max()
    
    # st.metric 就是指标卡！
    m1.metric(label="公司总人数", value=f"{total_people} 人")
    m2.metric(label="全公司平均工资", value=f"{avg_salary:.2f} 元")
    m3.metric(label="最高工资", value=f"{max_salary} 元")
    
    st.divider()
    
    # ==========================================
    # 2. 👇 标签页切换（把内容分门别类）
    # ==========================================
    # 把页面分成两个标签页：一个是"数据图表"，一个是"AI 点评"
    tab1, tab2 = st.tabs(["📊 数据图表", "🤖 AI 智能总结"])
    
    with tab1:
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("📄 原始数据预览")
            st.dataframe(df)
        with col2:
            st.subheader("📈 部门薪水对比图")
            all_depts = df["部门"].unique()
            selected_depts = st.multiselect("请选择你想对比的部门：", all_depts, default=all_depts)
            filtered_df = df[df["部门"].isin(selected_depts)]
            
            fig, ax = plt.subplots(figsize=(8, 5))
            if not filtered_df.empty:
                dept_salary = filtered_df.groupby("部门")["工资"].mean()
                dept_salary.plot(kind='bar', color='#4CAF50', ax=ax, edgecolor='black')
                ax.set_ylabel("平均工资 (元)")
                plt.xticks(rotation=0)
                plt.tight_layout()
                st.pyplot(fig)
                
    with tab2:
        # 这里放昨天的 AI 点评功能
        st.subheader("🤖 傲娇猫娘的评价")
        if st.button("让 AI 分析一下这份数据"):
            if filtered_df.empty:
                st.error("没有数据可以分析哦！")
            else:
                data_text = filtered_df.to_string(index=False)
                prompt = f"""
                你是一个傲娇、毒舌的二次元猫娘，说话必须带'喵'。
                主人刚刚上传了一份员工薪水表，数据如下：
                {data_text}
                请你根据这份数据，写一段 100 字以内的毒舌点评，指出谁的工资最高，谁最惨，狠狠地吐槽主人喵！
                """
                with st.spinner("AI 正在疯狂算账..."):
                    resp = client.chat.completions.create(
                        model="deepseek-chat",
                        messages=[{"role": "user", "content": prompt}]
                    )
                    st.info(resp.choices[0].message.content)
            
