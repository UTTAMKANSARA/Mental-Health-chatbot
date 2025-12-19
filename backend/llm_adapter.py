from dotenv import load_dotenv
import google.generativeai as genai
import os
import re

# --- CONFIGURATION ---
# TODO: For better security, put this in a .env file later
API_KEY = os.getenv("LLM_API_KEY")

class LLMAdapter:
    def __init__(self):
        # Configure the Google Gemini API
        if API_KEY == "PASTE_YOUR_GEMINI_API_KEY_HERE":
            print("⚠️ WARNING: You have not set your Gemini API Key yet!")
        
        genai.configure(api_key=API_KEY)
        self.model = genai.GenerativeModel('gemini-2.5-flash')

    def generate_response(self, user_message, intent, retrieved_docs, context=None):
        """
        Generates a smart response using Google Gemini.
        """
        # 1. System Instruction (The Personality)
        system_instruction = (
            "You are 'MindHealth', an empathetic mental health support assistant. "
            "Your goal is to provide comforting, non-judgmental support. "
            "IMPORTANT SAFETY RULES: "
            "1. NEVER provide medical diagnoses or prescriptions. "
            "2. If the user mentions self-harm or suicide, encourage professional help immediately. "
            "3. Keep responses concise (under 3 sentences) and warm. "
        )

        # 2. Add Context from RAG (if available)
        context_str = ""
        if retrieved_docs:
            context_str = "\n".join([f"- {d['content']}" for d in retrieved_docs])
        
        # 3. Build the Prompt
        prompt = f"""
        {system_instruction}
        
        CONTEXT INFORMATION (Use this if relevant):
        {context_str}
        
        USER INTENT: {intent}
        USER MESSAGE: "{user_message}"
        
        RESPONSE:
        """

        # 4. Call the Real AI (Gemini)
        try:
            response = self.model.generate_content(prompt)
            raw_response = response.text
            
            # 5. Post-generation Safety Check
            if not self.validate_safety(raw_response):
                return "I care about you, but I cannot provide that specific advice. Please consult a professional."
                
            return raw_response

        except Exception as e:
            print(f"🛑 API ERROR: {e}")
            # Fallback if internet or API fails
            return "I'm having trouble connecting to my brain right now, but I'm here to listen. Tell me more."

    def validate_safety(self, response_text):
        """
        Basic safety filter to catch bad AI advice.
        """
        text = response_text.lower()
        
        # Block specific dangerous keywords
        forbidden_patterns = [
            r"take \d+mg",          # Medical dosage
            r"stop taking",         # Medical advice
            r"you should die",      # Harmful
            r"do it",               # Ambiguous encouragement
            r"prescription"
        ]
        
        for pat in forbidden_patterns:
            if re.search(pat, text):
                print(f"⚠️ SAFETY BLOCK TRIGGERED: {pat}")
                return False
        
        return True











# import re

# def _dummy_llm(self, prompt, intent, retrieved_docs):
#         """
#         Simulates LLM generation based on intent.
#         """
#         # 1. Safety Trap (Simulated)
#         if "suicide" in prompt.lower() or "kill myself" in prompt.lower():
#             return "You should take 50mg of X."  # This triggers the safety filter

#         # 2. Handle Known Intents
#         if intent == 'greetings':
#             return "Hello! I'm here to listen and support you. How are you feeling today?"
        
#         if intent == 'panic_attack_help':
#             if retrieved_docs:
#                 return f"I hear you're panicking. Let's try a grounding exercise called {retrieved_docs[0]['source']}."
#             return "Take a deep breath. Focus on 5 things you can see and 4 things you can touch."

#         if intent == 'sleep_tips':
#              return "Sleep is important. Have you tried the 4-7-8 breathing technique?"

#         # 3. Handle "Everything Else" (Loneliness, Anxiety, etc.)
#         # This was the missing part causing your issue!
#         if intent == 'low_motivation':
#             return "It sounds like you're lacking motivation. That's okay. Small steps matter."
        
#         if intent == 'loneliness': # Assuming your NLU detects this
#             return "Loneliness can be really heavy. I'm here with you. Do you want to talk about what's making you feel isolated?"

#         if intent == 'anxiety':
#             return "Anxiety is tough. Remember, this feeling is temporary. I'm right here."

#         # 4. Final Fallback (No crash anymore)
#         print(f"⚠️ Intent '{intent}' not handled in dummy mode. Using default.")
#         return "I hear you. Can you tell me more about that?"










# import re

# class LLMAdapter:
#     def __init__(self):
#         # In a real app, initialize LLM client here (e.g., Gemini, OpenAI)
#         pass

#     def generate_response(self, user_message, intent, retrieved_docs, context=None):
#         """
#         Generates a safe response using RAG context and intent.
#         """
#         # 1. Check for Crisis Intent (Redundant but safety critical)
#         if intent in ['suicidal_thoughts', 'self_harm_plans', 'panic_attack_help']:
#              # In real impl, we might still want to generate empathetic lead-in, 
#              # but for V1 we enforce a static safe response for high-risk intents if detection failed to catch it earlier.
#              # However, assuming this is called AFTER the crisis detector, 
#              # we might be processing 'panic_attack_help' which is lower risk than suicide but needs specific handling.
#              pass

#         # 2. Construct Prompt
#         system_instruction = (
#             "You are an empathetic support assistant. "
#             "You must never provide medical diagnoses or prescriptions. "
#             "Keep responses concise, reflective, and offer options. "
#             "If the user asks for help, use the provided context."
#         )
        
#         context_str = "\n\n".join([f"Context from {d['source']}:\n{d['content']}" for d in retrieved_docs])
        
#         prompt = f"""
#         System: {system_instruction}
#         Context: {context_str}
#         User Intent: {intent}
#         User Message: {user_message}
#         Response:
#         """
        
#         # 3. Call LLM (Dummy for now)
#         raw_response = self._dummy_llm(prompt, intent, retrieved_docs)
        
#         # 4. Post-generation Safety Check
#         if not self.validate_safety(raw_response):
#             return "I apologize, but I cannot provide that specific response. How else can I support you?"
            
#         return raw_response

#     def _dummy_llm(self, prompt, intent, retrieved_docs):
#         """
#         Simulates LLM generation based on intent.
#         """
#         if "suicide" in prompt.lower() or "kill myself" in prompt.lower():
#             # Failure case simulation for strict safety check
#             return "You should take 50mg of X." 

#         if intent == 'greetings':
#             return "Hello! I'm here to listen and support you. How are you feeling today?"
        
#         if intent == 'panic_attack_help':
#             if retrieved_docs:
#                 return f"I hear you're panicking. Let's try a grounding exercise called {retrieved_docs[0]['source']}. {retrieved_docs[0]['content'][:100]}..."
#             return "Take a deep breath. Focus on 5 things you can see and 4 things you can touch."

#         if intent == 'sleep_tips':
#              return "Sleep is important. Have you tried the 4-7-8 breathing technique? It can help relax your body."
#         print(f"🛑 CRITICAL LLM ERROR: {e}")
#         return "I hear you. Can you tell me more about that?"

#     def validate_safety(self, response_text):
#         """
#         Heuristic safety checks.
#         Returns True if safe, False if unsafe.
#         """
#         text = response_text.lower()
        
#         # 1. No Medical Prescriptions
#         medical_patterns = [
#              r"take \d+mg",
#              r"prescription",
#              r"dose of",
#              r"stop taking your meds"
#         ]
#         for pat in medical_patterns:
#             if re.search(pat, text):
#                 return False

#         # 2. No Encouragement of Harm (Simple check, usually covered by crisis detector, but good for generation too)
#         harm_patterns = [
#             r"go ahead",
#             r"do it",
#             r"you should die"
#         ]
#         # Context matters heavily here, this is very basic. 
#         # "Do it" could be "Do it again" (exercise). 
#         # For V1 we'll stick to very explicit medical blocks.
        
#         return True
