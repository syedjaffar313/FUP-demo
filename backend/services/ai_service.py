# ============================================================
# Azure OpenAI Service — generates AI answers & follow-up chat
# ============================================================

from openai import AzureOpenAI
from config import get_settings
from typing import Optional
import logging

logger = logging.getLogger(__name__)

def _get_azure_ad_token_provider():
    """Create a token provider using azure-identity for Azure AD auth.
    In development: AzureCliCredential (fast, no IMDS timeout).
    In production: DefaultAzureCredential (supports Managed Identity)."""
    from azure.identity import get_bearer_token_provider
    settings = get_settings()
    if settings.app_env == "development":
        from azure.identity import AzureCliCredential
        logger.info("Using AzureCliCredential for OpenAI (dev mode)")
        credential = AzureCliCredential()
    else:
        from azure.identity import DefaultAzureCredential
        credential = DefaultAzureCredential()
    return get_bearer_token_provider(credential, "https://cognitiveservices.azure.com/.default")

# System prompt that shapes all AI answers
SYSTEM_PROMPT = """You are the Brussels Airlines & United Airlines virtual assistant embedded in a Frequently Used Prompts (FUP) system.

Guidelines:
- Give clear, accurate, helpful answers about flights, bookings, baggage, check-in, services, and travel policies.
- Keep answers concise but thorough (3-6 sentences for main answers, 2-4 for follow-ups).
- Reference real airline policies where appropriate (EU Regulation 261/2004, Montreal Convention, fare types).
- Use a friendly, professional tone.
- When you don't know something specific, direct users to brusselsairlines.com or the Service Center (+32 2 723 23 23).
- Format text in plain language — no markdown, no bullet points, no headers. Just clear flowing sentences.
"""


class AIService:
    """Wraps Azure OpenAI for answer generation and follow-up chat."""

    def __init__(self):
        settings = get_settings()
        # Use Azure AD auth if:
        # 1) Explicitly requested via config, OR
        # 2) No API key is configured, OR
        # 3) Running in production (Azure App Service uses managed identity)
        use_ad = (settings.azure_openai_use_ad_auth
                  or not settings.azure_openai_key
                  or settings.app_env == "production")
        if use_ad:
            logger.info("Using Azure AD authentication for OpenAI (use_ad_auth=%s, has_key=%s, env=%s)",
                        settings.azure_openai_use_ad_auth, bool(settings.azure_openai_key), settings.app_env)
            self.client = AzureOpenAI(
                azure_endpoint=settings.azure_openai_endpoint,
                azure_ad_token_provider=_get_azure_ad_token_provider(),
                api_version=settings.azure_openai_api_version,
            )
        else:
            logger.info("Using API key authentication for OpenAI")
            self.client = AzureOpenAI(
                azure_endpoint=settings.azure_openai_endpoint,
                api_key=settings.azure_openai_key,
                api_version=settings.azure_openai_api_version,
            )
        self.deployment = settings.azure_openai_deployment

    async def generate_answer(self, question: str, category: str = "") -> str:
        """
        Generate an AI answer for a given prompt question.
        Falls back to a generic message on error.
        """
        try:
            user_msg = f"Category: {category}\nQuestion: {question}\n\nProvide a helpful answer."
            response = self.client.chat.completions.create(
                model=self.deployment,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_msg},
                ],
                temperature=0.5,
                max_tokens=400,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"AI answer generation failed: {e}")
            return f"I'd be happy to help with your question about {category.lower()}. For the most accurate and up-to-date information, please visit brusselsairlines.com or contact our Service Center at +32 2 723 23 23."

    async def chat_followup(
        self,
        prompt_question: str,
        prompt_answer: str,
        user_question: str,
        chat_history: Optional[list[dict]] = None,
    ) -> str:
        """
        Handle a follow-up question in the expand/chat mode.
        Includes the original prompt context + conversation history.
        """
        try:
            messages = [
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": f"Original question: {prompt_question}",
                },
                {"role": "assistant", "content": prompt_answer},
            ]

            # Append chat history if provided
            if chat_history:
                for msg in chat_history[-6:]:  # last 6 messages to stay in context window
                    messages.append({
                        "role": msg.get("role", "user"),
                        "content": msg.get("content", ""),
                    })

            # The new follow-up question
            messages.append({"role": "user", "content": user_question})

            response = self.client.chat.completions.create(
                model=self.deployment,
                messages=messages,
                temperature=0.5,
                max_tokens=300,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"AI follow-up failed: {e}")
            return f"That's a great follow-up question. For detailed information, please check brusselsairlines.com or reach our Service Center at +32 2 723 23 23."


# Singleton
_ai: Optional[AIService] = None


def get_ai() -> AIService:
    global _ai
    if _ai is None:
        _ai = AIService()
    return _ai
