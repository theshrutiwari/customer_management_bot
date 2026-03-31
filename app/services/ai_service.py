import os
os.environ["PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION"] = "python"
import json
import logging
from datetime import datetime
import google.generativeai as genai
from .faq_service import fuzzy_search_faq
from .masking_service import mask_pii
from ..mongo_collections.services import get_all_services
from ..mongo_collections.products import get_all_products
from ..sql_models.appointment import Appointment
from ..sql_models.ticket import Ticket
from ..extensions import db

logger = logging.getLogger(__name__)

INTENT_CLASSES = [
    "greeting",
    "faq_query",
    "browse_services",
    "browse_products",
    "book_appointment",
    "check_booking",
    "staff_info",
    "escalate",
    "feedback",
    "unknown"
]

class AIService:
    def __init__(self, api_key):
        self.api_key = api_key
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
        else:
            self.model = None

    def _fallback_intent_classification(self, user_input):
        txt = user_input.lower()
        if any(w in txt for w in ["hi", "hello", "hey", "start"]):
            return "greeting", 0.9
        if any(w in txt for w in ["book", "appointment", "schedule"]):
            return "book_appointment", 0.8
        if any(w in txt for w in ["status", "check", "order"]):
            return "check_booking", 0.8
        if any(w in txt for w in ["services", "haircut", "facial", "menu"]):
            return "browse_services", 0.8
        if any(w in txt for w in ["product", "shampoo", "buy"]):
            return "browse_products", 0.8
        if any(w in txt for w in ["human", "agent", "support", "manager", "escalate"]):
            return "escalate", 0.9
        if "?" in txt or any(w in txt for w in ["what", "how", "when", "where", "hours"]):
            return "faq_query", 0.7
        return "unknown", 0.5

    def classify_intent(self, user_input, chat_history):
        if not self.model:
            return self._fallback_intent_classification(user_input)
            
        system_prompt = f"""
        You are an intent classifier for GlamStudio Salon.
        Available intents: {INTENT_CLASSES}
        
        Analyze the user's latest message and return ONLY a JSON response like this:
        {{"intent": "intent_from_list", "confidence": 0.95}}
        """
        
        try:
            prompt = f"{system_prompt}\nUser Message: {user_input}"
            # Send a prompt requiring JSON response
            resp = self.model.generate_content(prompt)
            # Find JSON in response
            text = resp.text
            start = text.find("{")
            end = text.rfind("}") + 1
            if start != -1 and end != -1:
                js = json.loads(text[start:end])
                return js.get("intent", "unknown"), float(js.get("confidence", 0.5))
        except Exception as e:
            logger.error(f"Gemini API Error: {e}")
            
        return self._fallback_intent_classification(user_input)

    def generate_response(self, user_input, intent, chat_history, session_id):
        # Mask PII in user input for safety before passing to LLM if needed
        masked_input = mask_pii(user_input)
        
        # 1. Execute tools based on intent
        tool_data = {}
        
        if intent == "faq_query":
            faqs = fuzzy_search_faq(masked_input)
            if faqs:
                tool_data["faqs"] = faqs
            else:
                intent = "escalate" # Fallback if not found
                
        elif intent == "browse_services":
            services = get_all_services(active_only=True)
            tool_data["services"] = [{"name": s["name"], "price": s["price"]} for s in services]
            
        elif intent == "browse_products":
             products = get_all_products()
             tool_data["products"] = [{"name": p["name"], "price": p["price"]} for p in products]

        elif intent == "check_booking":
             # Extract Ref code using primitive regex or just prompt user
             # Since we don't have full slot filling here, we just return a placeholder response
             pass 

        elif intent == "escalate":
             # Create Ticket
             ref_num = f"TKT-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
             new_ticket = Ticket(
                 session_id=session_id,
                 ref_number=ref_num,
                 # Normally we'd serialize chat history here
                 transcript=[{"role": m["role"], "content": m["content"]} for m in chat_history[-5:]] if chat_history else []
             )
             db.session.add(new_ticket)
             db.session.commit()
             tool_data["ticket_ref"] = ref_num
        
        # 2. Generate final response
        if not self.model: # Fallback static responses
            return self._static_response(intent, tool_data)
            
        # Using Gemini to generate contextual response
        context = f"Intent: {intent}\nData from system: {json.dumps(tool_data)}\n"
        sys_prompt = """You are GlamBot, a luxury salon assistant. Be polite, concise, and helpful.
        If data is provided, use it to answer the user. If they want to book, tell them to use the 'Book Appointment' button.
        Do not make up fake data."""
        
        try:
            resp = self.model.generate_content(f"{sys_prompt}\n{context}\nUser: {masked_input}")
            return resp.text, tool_data
        except Exception as e:
            logger.error(f"Gemini generation error: {e}")
            return self._static_response(intent, tool_data)

    def _static_response(self, intent, tool_data):
        if intent == "greeting":
            return "Welcome to GlamStudio! How can I help you sparkle today?", {}
        elif intent == "faq_query" and "faqs" in tool_data:
            return f"I found an answer for you: {tool_data['faqs'][0]['answer']}", tool_data
        elif intent == "browse_services":
            s_list = ", ".join([s['name'] for s in tool_data.get('services', [])[:5]])
            return f"Some of our popular services include: {s_list}. You can view more or book directly below!", tool_data
        elif intent == "escalate" and "ticket_ref" in tool_data:
            return f"I've escalated your issue. One of our human staff will review it. Your ticket reference is {tool_data['ticket_ref']}.", tool_data
        elif intent == "book_appointment":
            return "I'd love to help you book! Please use the 'Book Appointment' button below to select your service and time.", {}
        return "I'm still learning and didn't quite catch that. Would you like to speak to a human staff member?", {}
