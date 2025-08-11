import streamlit as st
from api_utils import get_api_response


def display_chat_interface():

    st.header("Hey! upload your docs, lets have a chat!")
    messages = st.container(height=400, border=True)

    # Chat interface
    for message in st.session_state.messages:
        with messages.chat_message(message["role"]):
            st.markdown(message["content"])

    if prompt := st.chat_input("Query:"):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with messages.chat_message("user"):
            st.markdown(prompt)

        with st.spinner("Generating response..."):
            response = get_api_response(prompt, st.session_state.session_id, st.session_state.model)
            
            if response:
                st.session_state.session_id = response.get('session_id')
                st.session_state.messages.append({"role": "assistant", "content": response['answer']})
                
                with messages.chat_message("assistant"):
                    st.markdown(response['answer'])

            else:
                st.error("Failed to get a response from the API. Please try again.")                           

