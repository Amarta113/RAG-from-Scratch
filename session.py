import uuid
from datetime import datetime
import json
import groq
from chroma_utils import semantic_search, get_context_with_sources
import os
from dotenv import load_dotenv

conversations = {}

#os.environ["GROQ_API_KEY"]=os.getenv("GROQ_API_KEY")
API_KEY = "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"

client = groq.Groq(api_key=API_KEY)

def create_session():
    session_id = str(uuid.uuid4())
    conversations[session_id] = []
    return session_id

def add_message(session_id: str, role:str, content:str):
    if session_id not in conversations:
        conversations[session_id] = []

    conversations[session_id].append({
        "role": role,
        "content": content,
        "timestamp": datetime.now().isoformat()
    })

def get_conversation_history(session_id: str, max_messages: int = None):
    if session_id not in conversations:
        return []
    
    history = conversations[session_id]
    if max_messages:
        history = history[-max_messages:]

    return history

# formating conversation history

def format_history_for_prompt(session_id: str, max_messages: int = 5):
    history = get_conversation_history(session_id, max_messages)
    formatted_history = ""

    for msg in history:
        role = "Human" if msg['role'] == "user" else "Assistant"
        formatted_history += f"{role}: {msg['content']}\n\n"
    return formatted_history.strip()

def contextualize_query(query:str, conversation_history: str, client: groq.Groq, model: str = "llama-3.1-8b-instant"):
    contextualize_prompt = '''Given a chat history and the latest user question which might reference context in the chat history, formulate a stadalone question which can be understood without the chat history. Do Not answer the question, just reformulate it if needed and otherwise return it as is.'''

    print("Model received:", model)
    print("Type:", type(model))

    try:
        completion = client.chat.completions.create(
            model = model,
            messages=[
                {'role': "system", "content": contextualize_prompt},
                {"role": "user", "content": f"Chat history:\n{conversation_history}\n\nQuestion:\n{query}"}
            ]
        )
        return completion.choices[0].message.content
    except Exception as e:
        print(f"Error contextualizing query: {str(e)}")
        return query
        
# combining rag components
def get_prompt(context, conversation_history, query):
    prompt = f"""Based on the following context and conversation history, please provide a relevant and contextual response.
        If the answer cannot be derived from the context, only user the  conversation history or say "I cannot answer thsi based on the provided information."
        Context from documents:
        {context}
        Previous conversation:
        {conversation_history}
        Human: {query}
        Assistant: 
    """
    return prompt 

def generate_response(query: str, context: str, conversation_history: str = "", model: str = "llama-3.1-8b-instant"):

    print("Model received:", model)
    print("Type:", type(model))

    prompt = get_prompt(context, conversation_history, query)

    response = client.chat.completions.create(
        model = model,
        messages=[
            {"role": "system", "content": prompt}
        ],
        temperature=0,
        max_tokens=500
    )

    return response.choices[0].message.content

def conversational_rag_query(collection, query: str, session_id: str,n_chunks: int = 3, model="llama-3.1-8b-instant"):
    
    conversation_history = format_history_for_prompt(session_id)
    query = contextualize_query(query, conversation_history, client, model=model)

    print("Contextualized query: ", query)

    context, sources = get_context_with_sources(
        semantic_search(collection, query, n_chunks)
    )
    print("Context:", context)
    print("Sources:", sources)

    response = generate_response(query, context, conversation_history, model=model)

    add_message(session_id, "user", query)
    add_message(session_id, "assistant", response)

    return response, sources
