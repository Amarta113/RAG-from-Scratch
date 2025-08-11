import streamlit as st
from api_utils import upload_document

def display_sidebar():

    with st.sidebar:
        with st.container():
            st.markdown("## ⚙️ Settings", unsafe_allow_html=True)
            st.markdown("---")
        model_option = ["llama-3.1-8b-instant", "meta-llama/llama-guard-4-12b", "gemma2-9b-it"]
        st.sidebar.selectbox("Select Model", options=model_option, key="model")

        # Sidebar: Upload docs
        st.sidebar.header("Upload Document")
        upload_file = st.sidebar.file_uploader("Choose as file", type = ['pdf', 'docx'])
        if upload_file is not None:
            if st.sidebar.button("Upload"):
                with st.spinner("Uploading..."):
                    upload_response = upload_document(upload_file)
                    if upload_response:
                        st.sidebar.success(f"File {upload_file.name} uploaded successfully. ")
    