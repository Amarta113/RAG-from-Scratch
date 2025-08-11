import streamlit as st
import requests

def get_api_response(question, session_id, model):
    headers = {'accept': 'application/json', 'Content-Type': 'application/json'}
    data = {"question": question, "model": model}
    if session_id:
        data['session_id'] = session_id

    try:
        response = requests.post("http://localhost:8000/chat", headers=headers, json=data, timeout=60)
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"API request failed with status code {response.status_code}: {response.text}")
            return None
    except Exception as e:
        st.error(f"An error occurred: {str(e)}")
        return None


def upload_document(file):
    try: 
        files = {'file': (file.name, file, file.type)}
        response = requests.post('http://localhost:8000/upload-doc', files=files)
        if response.status_code == 200:
            return response.json()
        
        else:
            st.error(f'Failed to upload file. Error: {response.status_code}')
            return None
        
    except Exception as e:
        st.error(f'An error occurred while uploading the file: {str(e)}')
        return None
    
