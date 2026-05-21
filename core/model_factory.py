
from langchain_ollama import ChatOllama

def get_llm():
    return ChatOllama(model="gemma3:12b-cloud", temperature=0.7)    