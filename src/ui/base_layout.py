import streamlit as st

def base_layout():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Climate+Crisis:YEAR@1979&family=Merriweather:ital,opsz,wght@0,18..144,300..900;1,18..144,300..900&family=Outfit:wght@100..900&family=Rubik:ital,wght@0,300..900;1,300..900&family=Science+Gothic:wght@100..900&display=swap');
        body, .stApp, p, h1, h2, h3, h4, h5, h6, span {
            font-family: 'Outfit', 'Rubik', 'Merriweather', sans-serif !important;
            color: #E0E3FF ;
        }
        h1{
            font-family: 'Climate Crisis', 'Outfit', sans-serif !important;
        }
        .stApp{
            background-color: #5865F2;
        }
        #MainMenu,
        header,
        footer{
            visibility: hidden;
            margin: 0 !important;
            padding: 0 !important;
            height: 0 !important;
            min-height: 0 !important;
        }
        [data-testid="stAppViewContainer"],
        [data-testid="stAppViewContainer"] > .main,
        [data-testid="stAppViewContainer"] > .main > div {
            padding-top: 0 !important;
            padding-bottom: 0 !important;
            margin-top: 0 !important;
            margin-bottom: 0 !important;
        }
      
        }
        </style>
""",        unsafe_allow_html=True
    )
def base_layout_dashbord():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Climate+Crisis:YEAR@1979&family=Merriweather:ital,opsz,wght@0,18..144,300..900;1,18..144,300..900&family=Outfit:wght@100..900&family=Rubik:ital,wght@0,300..900;1,300..900&family=Science+Gothic:wght@100..900&display=swap');
        body, .stApp, p, h1, h2, h3, h4, h5, h6, span {
            font-family: 'Outfit', 'Rubik', 'Merriweather', sans-serif !important;
            color: #000 !important;
        }
        h1{
            font-family: 'Climate Crisis', 'Outfit', sans-serif !important;
        }
        .stApp{
            background-color: #E0E3F8;
        }
        #MainMenu,
        header,
        footer{
            visibility: hidden;
            margin: 0 !important;
            padding: 0 !important;
            height: 0 !important;
            min-height: 0 !important;
        }
        [data-testid="stAppViewContainer"],
        [data-testid="stAppViewContainer"] > .main,
        [data-testid="stAppViewContainer"] > .main > div {
            padding-top: 0 !important;
            padding-bottom: 0 !important;
            margin-top: 0 !important;
            margin-bottom: 0 !important;
        }
        </style>
""",        unsafe_allow_html=True
    )