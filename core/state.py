from typing import TypedDict

class AgentState(TypedDict):
    lead_id: int
    company_name: str
    phone_number: str      
    contact_name: str      
    company_industry: str  
    draft_message: str
    retry_count: int
    status: str