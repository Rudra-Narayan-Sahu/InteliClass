import streamlit as st
from src.ui.base_layout import base_layout

def home_screen():
    st.markdown("<h1 style='text-align: center ,margin:0;'>Welcome to AI Based Attendence System Classroom</h1>", unsafe_allow_html=True)

    base_layout()
    col1,col2=st.columns(2)
    with col1:
        st.markdown("""
        <div class="Teacher-Login home-screen">
        <h2>Teacher Portal</h2>
        <img src="https://cdn-icons-png.flaticon.com/512/2883/2883939.png" alt="Teacher Login" class="login-icon">
        </div>
        <style>
        .home-screen {
            text-align: center;
            padding: 50px;
        }
        .login-icon {
            width: 100px;
            height: 100px;
            margin-bottom: 20px;
        }
        </style>
        """
        ,unsafe_allow_html=True)
        if st.button("Teacher Login",type="primary", use_container_width=True):
            st.session_state['login_status'] = "Teacher"
            st.rerun()
    with col2:
        st.markdown("""
        <div class="Student-Login home-screen">
        <h2 style="color: #0f1724;">Student Portal</h2>
        <img src="https://cdn-icons-png.flaticon.com/512/5850/5850276.png" alt="Student Login" class="login-icon">
        </div>
        <style>
        .home-screen {
            border-radius: 2.5rem;
            height: 300px;
            text-align: center;
            padding: 50px;
            background-color:#bec5ed;

        }
        .Student-Login h2 {
        color: #0f1724 !important;
        }
        .login-icon {
            width: 150px;
            height: 150px;
            padding-bottom: 30px;
        }
        .stButton button {
        border-radius: 2.5rem;
        margin-top: 20px;
        }
        </style>
        """        ,unsafe_allow_html=True)
        if st.button("Student Login",type="primary", use_container_width=True,):
            st.session_state['login_status'] = "Student"
            st.rerun()

