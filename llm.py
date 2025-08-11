import os 
from groq import Groq
from dotenv import load_dotenv
from chroma_utils import semantic_search, get_context_with_sources
load_dotenv()

API_KEY = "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"
#os.environ["GROQ_API_KEY"]=os.getenv("GROQ_API_KEY")

client = Groq(api_key=API_KEY)

def get_prompt(context:str, conversation_history: str, query: str):
    '''Generate a prompt combining context, history, and query'''

    #prompt = f"""Base on the following context and conversationt history, please provide a relevant adn contextual repsonse. If the answer cannot be derived from the context, only use the conversation history or say 'I cannot answer this based on the provided information.' 
    prompt =  f"""
        You are an AI assistant helping users with questions based on uploaded documents and previous conversation.

        IMPORTANT:
        - Only use the provided CONTEXT to answer if it's relevant.
        - If the answer is not found in the context, rely on the conversation history.
        - If still unsure, respond with: "I cannot answer this based on the provided information."

        == CONTEXT ==
    Context from documents: {context}
    Previous conversation: {conversation_history}
    Human: {query}
    Assistant: 
    """
    return prompt

# reponst generation:
def generate_response(query: str, context: str, conversation_history: str = "", model: str = "llama-3.1-8b-instant"):
    print("[1] Inside generate_response")
    
    prompt = get_prompt(context, conversation_history, query)
    print("[2] Prompt built. Length:", len(prompt))
    print("[3] Preview:", prompt[:300])

    try:
        print("[4] Calling Groq...")
        response = client.chat.completions.create(
            model=model,
            messages=[
                #{"role": "system", "content": "You are a helpful assistant."},
                {"role": "system", "content": (
                    "You are a knowledgeable and reliable assistant. "
                    "Your goal is to answer user questions based *strictly* on the provided document context and conversation history. "
                    "If the context does not contain enough information to answer, respond with: "
                    "'I cannot answer this based on the provided information.' "
                    "Avoid guessing or adding extra knowledge."
                )},
                {"role": "user", "content": prompt}
            ],
            temperature=0,
            max_tokens=500
        )
        print("🟢 [5] Got response!")
        return response.choices[0].message.content

    except Exception as e:
        print("🔴 [6] Error calling Groq:", e)
        raise RuntimeError(f"LLM call failed: {str(e)}")

    
def rag_query(collection, query:str, n_chunks: int = 4, model: str = "llama-3.1-8b-instant"):
    results = semantic_search(collection, query, n_chunks)
    context, sources = get_context_with_sources(results)
    #generate reponse
    response = generate_response(query, context, "", model)
    return response, sources




