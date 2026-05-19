import streamlit as st
from src.screen.home_screen import home_screen
from src.screen.student_screen import student_screen
from src.screen.teacher_screen import teacher_screen
def main():
    if 'login_status' not in st.session_state:
        st.session_state['login_status'] = None
    match st.session_state['login_status']:
        case "Teacher":
            st.write("Welcome, Teacher!")
            teacher_screen()
        case "Student":
            st.write("Welcome, Student!")
            student_screen()
        case _:
            home_screen()
main()
