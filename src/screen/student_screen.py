import streamlit as st

def student_screen():
    st.title("Hello Student!")
    btn=st.button("Logout",type="primary")
    if btn:
        st.session_state['login_status']=None
        st.rerun()
