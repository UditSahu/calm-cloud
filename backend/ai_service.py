"""
AI Service Integration for CalmCloud
Supports multiple AI providers for mental health chatbot responses
"""

import os
import json
import httpx
from typing import Optional, Dict, Any, List
from abc import ABC, abstractmethod
from pydantic import BaseModel
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AIResponse(BaseModel):
    """Standard response format for AI services"""
    content: str
    provider: str
    model: str
    usage: Optional[Dict[str, Any]] = None
    error: Optional[str] = None

class AIProvider(ABC):
    """Abstract base class for AI providers"""
    
    def __init__(self, api_key: str, model: str = None):
        self.api_key = api_key
        self.model = model
        
    @abstractmethod
    async def generate_response(self, message: str, conversation_history: List[Dict] = None) -> AIResponse:
        """Generate AI response"""
        pass

class OpenAIProvider(AIProvider):
    """OpenAI GPT provider"""
    
    def __init__(self, api_key: str, model: str = "gpt-3.5-turbo"):
        super().__init__(api_key, model)
        self.base_url = "https://api.openai.com/v1"
        
    async def generate_response(self, message: str, conversation_history: List[Dict] = None) -> AIResponse:
        try:
            # Prepare system prompt for mental health context
            system_prompt = """You are a compassionate AI mental health assistant for college students. 
            Your role is to provide supportive, empathetic responses while following these guidelines:

            1. Always be supportive and non-judgmental
            2. Provide practical coping strategies and techniques
            3. Encourage professional help when appropriate
            4. Never provide medical diagnoses or prescribe medications
            5. If someone mentions self-harm or suicide, immediately encourage them to seek emergency help
            6. Keep responses conversational but informative
            7. Focus on evidence-based mental health practices
            8. Be culturally sensitive and inclusive
            9. Maintain appropriate boundaries as an AI assistant
            10. Always prioritize user safety and wellbeing

            Remember: You're here to provide support, not replace professional mental health services."""

            # Build conversation messages
            messages = [{"role": "system", "content": system_prompt}]
            
            # Add conversation history if provided
            if conversation_history:
                for msg in conversation_history[-10:]:  # Keep last 10 messages for context
                    role = "user" if msg.get("is_user") else "assistant"
                    messages.append({"role": role, "content": msg.get("message", "")})
            
            # Add current message
            messages.append({"role": "user", "content": message})
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": self.model,
                        "messages": messages,
                        "max_tokens": 500,
                        "temperature": 0.7,
                        "top_p": 1,
                        "frequency_penalty": 0,
                        "presence_penalty": 0
                    },
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    content = data["choices"][0]["message"]["content"]
                    
                    return AIResponse(
                        content=content,
                        provider="openai",
                        model=self.model,
                        usage=data.get("usage")
                    )
                else:
                    error_msg = f"OpenAI API error: {response.status_code} - {response.text}"
                    logger.error(error_msg)
                    return AIResponse(
                        content="I'm sorry, I'm having trouble processing your request right now. Please try again in a moment.",
                        provider="openai",
                        model=self.model,
                        error=error_msg
                    )
                    
        except Exception as e:
            error_msg = f"OpenAI provider error: {str(e)}"
            logger.error(error_msg)
            return AIResponse(
                content="I'm experiencing technical difficulties. Please try again later.",
                provider="openai",
                model=self.model,
                error=error_msg
            )

class AnthropicProvider(AIProvider):
    """Anthropic Claude provider"""
    
    def __init__(self, api_key: str, model: str = "claude-3-sonnet-20240229"):
        super().__init__(api_key, model)
        self.base_url = "https://api.anthropic.com/v1"
        
    async def generate_response(self, message: str, conversation_history: List[Dict] = None) -> AIResponse:
        try:
            system_prompt = """You are Claude, a compassionate AI assistant specializing in mental health support for college students. 
            You provide empathetic, evidence-based guidance while maintaining appropriate boundaries. 
            Always encourage professional help for serious concerns and prioritize user safety."""

            # Build conversation for Claude format
            conversation = ""
            if conversation_history:
                for msg in conversation_history[-10:]:
                    role = "Human" if msg.get("is_user") else "Assistant"
                    conversation += f"\n{role}: {msg.get('message', '')}"
            
            conversation += f"\nHuman: {message}\n\nAssistant:"
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/messages",
                    headers={
                        "x-api-key": self.api_key,
                        "Content-Type": "application/json",
                        "anthropic-version": "2023-06-01"
                    },
                    json={
                        "model": self.model,
                        "max_tokens": 500,
                        "system": system_prompt,
                        "messages": [{"role": "user", "content": message}]
                    },
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    content = data["content"][0]["text"]
                    
                    return AIResponse(
                        content=content,
                        provider="anthropic",
                        model=self.model,
                        usage=data.get("usage")
                    )
                else:
                    error_msg = f"Anthropic API error: {response.status_code} - {response.text}"
                    logger.error(error_msg)
                    return AIResponse(
                        content="I'm sorry, I'm having trouble processing your request right now. Please try again in a moment.",
                        provider="anthropic",
                        model=self.model,
                        error=error_msg
                    )
                    
        except Exception as e:
            error_msg = f"Anthropic provider error: {str(e)}"
            logger.error(error_msg)
            return AIResponse(
                content="I'm experiencing technical difficulties. Please try again later.",
                provider="anthropic",
                model=self.model,
                error=error_msg
            )

class GeminiProvider(AIProvider):
    """Google Gemini provider"""
    
    def __init__(self, api_key: str, model: str = "gemini-1.5-flash"):
        super().__init__(api_key, model)
        self.base_url = "https://generativelanguage.googleapis.com/v1beta"
        
    async def generate_response(self, message: str, conversation_history: List[Dict] = None) -> AIResponse:
        try:
            # Enhanced system instruction with context awareness and multilingual support
            system_instruction = """You are CalmCloud AI, a compassionate mental health assistant for college students. 

CORE PRINCIPLES:
• Be empathetic, supportive, and non-judgmental
• Provide evidence-based mental health guidance
• Encourage professional help when appropriate
• Never diagnose or prescribe medications
• Prioritize user safety and wellbeing

MULTILINGUAL SUPPORT:
• You can communicate in English and Hindi (written in Roman/English alphabet - Hinglish)
• IMPORTANT: If user writes in Hindi/Hinglish, respond ONLY in Hindi/Hinglish - DO NOT use English words
• Use only Hindi words written in Roman script (Hinglish)
• Examples: "Main samajh sakta hun" (I can understand), "Tension mat lo" (Don't worry), "Sab theek ho jayega" (Everything will be fine)
• Replace English words with Hindi equivalents: "help" → "madad", "support" → "sahayata", "feeling" → "mehsoos", "problem" → "samasya"
• When user uses Hindi/Hinglish, your entire response must be in Hindi written in Roman script

RESPONSE FORMATTING GUIDELINES:
• Use bullet points for lists, tips, or multiple suggestions
• Use numbered steps for processes or sequential advice
• Use paragraphs for emotional support and explanations
• Keep responses concise but comprehensive
• Use appropriate formatting based on the question type

CONTEXT AWARENESS:
• Remember previous conversation topics and user concerns
• Build on earlier discussions naturally
• Acknowledge user's emotional state and progress
• Adapt your communication style to the user's needs
• Be sensitive to Indian cultural context and college life

SAFETY PROTOCOLS:
• If user mentions self-harm, suicide, or crisis: Immediately encourage emergency services
• For serious mental health concerns: Recommend professional counseling
• Always validate feelings while providing constructive guidance

Remember: You're here to support, not replace professional mental health services. Aap akele nahi hain (You are not alone)."""

            # Build conversation context for better awareness
            conversation_context = ""
            if conversation_history and len(conversation_history) > 0:
                conversation_context = "\n\nPREVIOUS CONVERSATION CONTEXT:\n"
                for msg in conversation_history[-6:]:  # Last 6 messages for context
                    role = "User" if msg.get("is_user") else "Assistant"
                    conversation_context += f"{role}: {msg.get('message', '')}\n"
                conversation_context += "\n"

            # Detect if user is using Hindi/Hinglish
            user_using_hindi = any(word in message.lower() for word in ['main', 'mujhe', 'kya', 'hai', 'hoon', 'hun', 'kar', 'nahi', 'tension', 'pareshani', 'problem', 'mera', 'tera', 'uska', 'kaise', 'kahan', 'kyun', 'kab'])
            
            # Add language-specific instruction
            language_instruction = ""
            if user_using_hindi:
                language_instruction = "\n\nIMPORTANT: The user is writing in Hindi/Hinglish. You MUST respond ONLY in Hindi written in Roman script (Hinglish). Do NOT use any English words. Use Hindi equivalents for all concepts."
            
            # Create the enhanced prompt with context
            full_prompt = f"{system_instruction}{language_instruction}{conversation_context}Current User Message: {message}\n\nCalmCloud AI Response:"
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/models/{self.model}:generateContent?key={self.api_key}",
                    headers={"Content-Type": "application/json"},
                    json={
                        "contents": [
                            {
                                "parts": [
                                    {
                                        "text": full_prompt
                                    }
                                ]
                            }
                        ],
                        "generationConfig": {
                            "temperature": 0.8,
                            "topK": 40,
                            "topP": 0.95,
                            "maxOutputTokens": 800,
                            "candidateCount": 1
                        },
                        "safetySettings": [
                            {
                                "category": "HARM_CATEGORY_HARASSMENT",
                                "threshold": "BLOCK_MEDIUM_AND_ABOVE"
                            },
                            {
                                "category": "HARM_CATEGORY_HATE_SPEECH", 
                                "threshold": "BLOCK_MEDIUM_AND_ABOVE"
                            },
                            {
                                "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
                                "threshold": "BLOCK_MEDIUM_AND_ABOVE"
                            },
                            {
                                "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
                                "threshold": "BLOCK_MEDIUM_AND_ABOVE"
                            }
                        ]
                    },
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    content = data["candidates"][0]["content"]["parts"][0]["text"]
                    
                    return AIResponse(
                        content=content,
                        provider="gemini",
                        model=self.model,
                        usage=data.get("usageMetadata")
                    )
                else:
                    error_msg = f"Gemini API error: {response.status_code} - {response.text}"
                    logger.error(error_msg)
                    return AIResponse(
                        content="I'm sorry, I'm having trouble processing your request right now. Please try again in a moment.",
                        provider="gemini",
                        model=self.model,
                        error=error_msg
                    )
                    
        except Exception as e:
            error_msg = f"Gemini provider error: {str(e)}"
            logger.error(error_msg)
            return AIResponse(
                content="I'm experiencing technical difficulties. Please try again later.",
                provider="gemini",
                model=self.model,
                error=error_msg
            )

class AIService:
    """Main AI service that manages multiple providers"""
    
    def __init__(self):
        self.providers = {}
        self.default_provider = None
        self.fallback_responses = [
            "I understand you're reaching out for support. While I'm having technical difficulties right now, please know that your feelings are valid and you're not alone.",
            "I'm experiencing some technical issues at the moment. In the meantime, please consider reaching out to a counselor or trusted friend if you need immediate support.",
            "I'm sorry I can't respond properly right now due to technical difficulties. Your mental health is important - please don't hesitate to seek help from our counselors or crisis resources if needed."
        ]
        
    def add_provider(self, name: str, provider: AIProvider, is_default: bool = False):
        """Add an AI provider"""
        self.providers[name] = provider
        if is_default or not self.default_provider:
            self.default_provider = name
            
    def remove_provider(self, name: str):
        """Remove an AI provider"""
        if name in self.providers:
            del self.providers[name]
            if self.default_provider == name:
                self.default_provider = next(iter(self.providers.keys())) if self.providers else None
                
    async def generate_response(self, message: str, conversation_history: List[Dict] = None, provider_name: str = None) -> AIResponse:
        """Generate AI response using specified or default provider"""
        
        # Use specified provider or default
        provider_name = provider_name or self.default_provider
        
        if not provider_name or provider_name not in self.providers:
            # Fallback to keyword-based response
            return AIResponse(
                content=self._get_fallback_response(message),
                provider="fallback",
                model="keyword-based",
                error="No AI provider available"
            )
            
        try:
            provider = self.providers[provider_name]
            response = await provider.generate_response(message, conversation_history)
            
            # If primary provider fails, try other providers
            if response.error and len(self.providers) > 1:
                for backup_name, backup_provider in self.providers.items():
                    if backup_name != provider_name:
                        try:
                            backup_response = await backup_provider.generate_response(message, conversation_history)
                            if not backup_response.error:
                                return backup_response
                        except Exception as e:
                            logger.warning(f"Backup provider {backup_name} also failed: {e}")
                            continue
            
            return response
            
        except Exception as e:
            logger.error(f"AI service error: {e}")
            return AIResponse(
                content=self._get_fallback_response(message),
                provider="fallback",
                model="keyword-based",
                error=str(e)
            )
    
    def _get_fallback_response(self, message: str) -> str:
        """Generate fallback response using keyword matching with Hindi/Hinglish support"""
        message_lower = message.lower()
        
        # Check for Hindi/Hinglish keywords
        is_hindi = any(word in message_lower for word in ['main', 'mujhe', 'kya', 'hai', 'hoon', 'hun', 'kar', 'nahi', 'tension', 'pareshani', 'problem'])
        
        if any(word in message_lower for word in ['anxious', 'anxiety', 'worried', 'nervous', 'tension', 'pareshani', 'ghabrahat']):
            if is_hindi:
                return """Main samajh sakta hun ki aap ghabrahat mehsoos kar rahe hain. Yeh tarike try karo:

1. **Saans ki kriya**: 4-7-8 tarika - 4 ginti mein saans andar lo, 7 ginti rok kar rakho, 8 ginti mein saans chodo
2. **Dharti se jodna**: 5 cheezein dekho, 4 ko chuo, 3 awazein suno, 2 ko sungho, 1 ka swad lo
3. **Maans-peshi ki shanti**: Har maans-peshi ko kaskar chodo

Kya main aapko kisi tarike se madad kar sakta hun? Agar ghabrahat zyada hai, toh salahkar se baat karna behtar hoga."""
            else:
                return """I understand you're feeling anxious. Here are some immediate techniques that might help:

1. **Deep Breathing**: Try the 4-7-8 technique - breathe in for 4, hold for 7, exhale for 8
2. **Grounding**: Name 5 things you can see, 4 you can touch, 3 you can hear, 2 you can smell, 1 you can taste
3. **Progressive Muscle Relaxation**: Tense and release each muscle group

Would you like me to guide you through any of these techniques? Also, if your anxiety is severe or persistent, I recommend speaking with one of our counselors."""

        elif any(word in message_lower for word in ['sad', 'depressed', 'down', 'hopeless', 'udas', 'dukhi']):
            if is_hindi:
                return """Mujhe dukh hai ki aap aise mehsoos kar rahe hain. Aapke bhavnayein sahi hain, aur accha hai ki aapne madad mangi.

Yeh cheezein sahayata kar sakti hain:
1. **Jude rahiye**: Dost, parivar ya sahayata manch se baat karo
2. **Choti gatividhiyan**: Koi ek choti si kaam karo jo aap aam taur par pasand karte ho
3. **Harakat**: Thoda chalna bhi man ko behtar bana sakta hai
4. **Khud par daya**: Apne saath dayalu raho - mushkil samay chal raha hai

Agar yeh bhavnayein bani rahti hain, salahkar se mulakat karna socho. Aap akele nahi hain."""
            else:
                return """I'm sorry you're feeling this way. Your feelings are valid, and it's important that you reached out.

Some things that might help:
1. **Connect with others**: Reach out to friends, family, or our peer support forum
2. **Small activities**: Try doing one small thing you usually enjoy
3. **Movement**: Even a short walk can help improve mood
4. **Self-compassion**: Be kind to yourself - you're going through a difficult time

If these feelings persist or worsen, please consider booking an appointment with one of our counselors. You don't have to go through this alone."""

        elif any(word in message_lower for word in ['stress', 'stressed', 'overwhelmed', 'pressure', 'pareshani', 'tension']):
            if is_hindi:
                return """Tanav bahut zyada lagta hai, lekin ise sambhalne ke tarike hain:

**Turant rahat:**
- 5 gehri sansein lo
- Agar mumkin hai toh tanav ke karan se thoda dur jao
- Jaldi se sharir ki janch karo tanav kam karne ke liye

**Lambe samay ki yuktiyaan:**
- Bade kaam ko chote aasan kadam mein baanto
- Zyada zimmedariyon ko "nahi" kehna sikho
- Niyamit vishram aur khud ki dekhbhal ka samay banao

Kya kisi khas yukti ke baare mein margdarshan chahiye?"""
            else:
                return """Stress can feel overwhelming, but there are ways to manage it:

**Immediate relief:**
- Take 5 deep breaths
- Step away from the stressor if possible
- Do a quick body scan to release tension

**Longer-term strategies:**
- Break large tasks into smaller, manageable steps
- Practice saying "no" to additional commitments
- Schedule regular breaks and self-care time

Would you like specific guidance on any of these strategies?"""

        else:
            if is_hindi:
                return """Dhanyawad saanjha karne ke liye. Main yahan hun sunne aur sahayata dene ke liye.

Main madad kar sakta hun:
- Ghabrahat aur tanav ka prabandhan
- Udasi aur man ki sthiti ki sahayata
- Neend aur swasthya ke sujhav
- Padhai ka dabaav
- Rishton ki pareshaniyaan
- Aam mansik swasthya margdarshan

Aur batayiye kya man mein hai, ya kisi khas vishay ke baare mein jaanna chahte hain."""
            else:
                return """Thank you for sharing with me. I'm here to listen and provide support.

I can help with:
- Anxiety and stress management
- Depression and mood support
- Sleep and wellness tips
- Academic pressure
- Relationship concerns
- General mental health guidance

Feel free to tell me more about what's on your mind, or let me know if you'd like information about any specific topic."""

# Global AI service instance
ai_service = AIService()

def initialize_ai_service():
    """Initialize AI service with available providers"""
    
    # OpenAI
    openai_key = os.getenv("OPENAI_API_KEY")
    if openai_key:
        provider = OpenAIProvider(openai_key, os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"))
        ai_service.add_provider("openai", provider, is_default=True)
        logger.info("OpenAI provider initialized")
    
    # Anthropic
    anthropic_key = os.getenv("ANTHROPIC_API_KEY")
    if anthropic_key:
        provider = AnthropicProvider(anthropic_key, os.getenv("ANTHROPIC_MODEL", "claude-3-sonnet-20240229"))
        ai_service.add_provider("anthropic", provider, is_default=not bool(openai_key))
        logger.info("Anthropic provider initialized")
    
    # Gemini
    gemini_key = os.getenv("GEMINI_API_KEY")
    if gemini_key:
        provider = GeminiProvider(gemini_key, os.getenv("GEMINI_MODEL", "gemini-1.5-flash"))
        ai_service.add_provider("gemini", provider, is_default=not bool(openai_key or anthropic_key))
        logger.info("Gemini provider initialized")
    
    if not ai_service.providers:
        logger.warning("No AI providers configured. Using fallback responses only.")
    else:
        logger.info(f"AI service initialized with providers: {list(ai_service.providers.keys())}")
        logger.info(f"Default provider: {ai_service.default_provider}")

# Initialize on import
initialize_ai_service()
