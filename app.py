import streamlit as st
from supabase import create_client, Client
import pandas as pd
import plotly.express as px

# ====== 配置 Supabase ======
SUPABASE_URL = "https://tjysrnubcqunhayxeksr.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InRqeXNybnViY3F1bmhheXhla3NyIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjE3NDAyNDYsImV4cCI6MjA3NzMxNjI0Nn0.0ucxt6NED36W3AINIZGIEb1SpdDujnf69GT30yS8vS4"
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

st.set_page_config(page_title="Data Dashboard", layout="wide")

# ====== 登录 / 注册逻辑 ======
st.title("🔐 Supabase + Python 登录平台")

# 会话状态
if "user" not in st.session_state:
    st.session_state.user = None

if st.session_state.user is None:
    option = st.radio("选择操作", ["登录", "注册"])

    email = st.text_input("邮箱")
    password = st.text_input("密码", type="password")

    if option == "登录":
        if st.button("登录"):
            try:
                user = supabase.auth.sign_in_with_password({
                    "email": email,
                    "password": password
                })
                st.session_state.user = user
                st.success("登录成功！")
                st.rerun()
            except Exception as e:
                st.error(f"登录失败：{e}")
    else:
        if st.button("注册"):
            try:
                supabase.auth.sign_up({
                    "email": email,
                    "password": password
                })
                st.success("注册成功，请前往邮箱确认后再登录。")
            except Exception as e:
                st.error(f"注册失败：{e}")

else:
    st.sidebar.success(f"已登录：{st.session_state.user.user.email}")
    if st.sidebar.button("退出登录"):
        st.session_state.user = None
        st.rerun()

    st.header("📊 数据展示 Dashboard")

    # 从数据库读取数据
    data = supabase.table("users_info").select("*").execute()
    df = pd.DataFrame(data.data)

    # 显示表格
    st.subheader("用户数据表")
    st.dataframe(df)

    # 绘制图表
    if not df.empty:
        fig = px.bar(df, x="username", y="created_at", color="role",
                     title="用户注册时间分布")
        st.plotly_chart(fig, use_container_width=True)

    # 新增用户示例
    with st.form("add_user"):
        st.subheader("➕ 添加测试数据")
        name = st.text_input("用户名")
        email2 = st.text_input("邮箱地址")
        role = st.selectbox("角色", ["admin", "user"])
        submitted = st.form_submit_button("插入数据库")
        if submitted:
            supabase.table("users_info").insert({
                "username": name,
                "email": email2,
                "role": role
            }).execute()
            st.success("数据已插入！")
            st.rerun()
