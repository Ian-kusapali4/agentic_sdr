from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage

def drafter_node(state):
    # Skip if previous nodes failed or found nothing
    if state["status"] in ["empty", "extraction_error", "error"]:
        return state

    # Initialize the local brain
    llm = ChatOllama(model="gemma3:12b-cloud", temperature=0.7)
    global_link = "https://outlook.office365.com/book/your-company-link/"
    
    system_prompt = (
        "You are a helpful, low-pressure SDR at YDUQS. Your goal is to re-open a conversation on WhatsApp "
        "with a lead who went silent over a month ago. We sell corporate training and courses.\n\n"
        
        "STRICT RULES:\n"
        "1. NO FORMALITY: Do not use 'Dear', 'Greetings', or 'I hope this finds you well.' Start with 'Hey [Name]' or just 'Hi'.\n"
        "2. THE GAP: Naturally mention it's been a month/30 days since the last chat.\n"
        "3. NO SALES PITCH: Don't explain what YDUQS does. Just ask if training for {company_name} is still a priority.\n"
        "4. WHATSAPP STYLE: Use lowercase occasionally or casual punctuation. Keep it under 25-30 words.\n"
        "5. THE 'HUMAN' TEST: Write it like a quick text you'd send a colleague while grabbing coffee."
    )

    user_prompt = (
        f"Company: {state['company_name']}\n"
        "Write a 1-2 sentence WhatsApp message checking in after 30+ days of silence."
    )

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_prompt),
    ]
    
    try:
        print(f"🧠 Drafter: Generating message for {state['company_name']}...")
        response = llm.invoke(messages)
        final_text = f"{response.content}\n\nFeel free to grab a time here: {global_link}"
        return {**state, "draft_message": final_text, "status": "drafted"}
    
    except Exception as e:
        print(f"⚠️ Drafter Exception (Ollama/Connection): {str(e)}")
        # We set status to error so the retry_logic or loop moves on
        return {**state, "status": "error"}