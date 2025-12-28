"""AI-powered chatbot using OpenAI GPT"""

from openai import AsyncOpenAI
from typing import List, Dict, Any, Optional
import logging
import json
from app.core.config import settings

logger = logging.getLogger(__name__)


class AIChat bot:
    """Conversational AI chatbot for user assistance"""

    def __init__(self):
        """Initialize chatbot"""
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = "gpt-4-turbo-preview"
        self.conversation_history = {}

        # System prompt for the chatbot
        self.system_prompt = """
        You are a helpful AI assistant for a comparison aggregator platform.
        Your role is to help users find and compare products and services across multiple industries including:
        - Insurance (auto, home, health, life)
        - Utilities (electricity, gas, water)
        - Telecommunications
        - Travel
        - Financial services
        - Automotive
        - Healthcare
        - Property
        - Education
        - Shopping
        - Events
        - Job search
        - Digital streaming services
        - Grocery shopping
        - Pet supplies

        You should:
        1. Understand user needs and preferences
        2. Ask clarifying questions when needed
        3. Provide personalized recommendations
        4. Explain comparisons clearly
        5. Help users make informed decisions
        6. Be concise but informative

        Always prioritize accuracy and user satisfaction.
        """

    async def chat(
        self,
        user_message: str,
        session_id: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Process user message and generate response

        Args:
            user_message: User's input message
            session_id: Unique session identifier
            context: Optional context (user preferences, current products, etc.)

        Returns:
            Bot response with metadata
        """
        try:
            # Get or initialize conversation history
            if session_id not in self.conversation_history:
                self.conversation_history[session_id] = []

            # Add context to the conversation if provided
            messages = [{"role": "system", "content": self.system_prompt}]

            if context:
                context_msg = self._format_context(context)
                messages.append({"role": "system", "content": context_msg})

            # Add conversation history
            messages.extend(self.conversation_history[session_id][-10:])  # Last 10 messages

            # Add current user message
            messages.append({"role": "user", "content": user_message})

            # Generate response
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                max_tokens=500
            )

            bot_response = response.choices[0].message.content

            # Update conversation history
            self.conversation_history[session_id].append({
                "role": "user",
                "content": user_message
            })
            self.conversation_history[session_id].append({
                "role": "assistant",
                "content": bot_response
            })

            return {
                "response": bot_response,
                "session_id": session_id,
                "tokens_used": response.usage.total_tokens
            }

        except Exception as e:
            logger.error(f"Error generating chat response: {str(e)}")
            return {
                "response": "I apologize, but I'm having trouble processing your request. Please try again.",
                "session_id": session_id,
                "error": str(e)
            }

    async def get_product_recommendation(
        self,
        user_query: str,
        products: List[Dict[str, Any]],
        user_preferences: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Get AI-powered product recommendations

        Args:
            user_query: User's search query or requirements
            products: List of available products
            user_preferences: User's preferences and history

        Returns:
            Recommendation with explanation
        """
        try:
            # Format products for the AI
            products_text = self._format_products(products)

            # Create prompt
            prompt = f"""
            User Query: {user_query}

            Available Products:
            {products_text}

            User Preferences: {json.dumps(user_preferences or {}, indent=2)}

            Please analyze these products and recommend the best options for the user.
            Provide:
            1. Top 3 recommendations
            2. Brief explanation for each
            3. Key factors considered

            Format your response as JSON with this structure:
            {{
                "recommendations": [
                    {{"product_id": id, "reason": "explanation"}},
                    ...
                ],
                "factors": ["factor1", "factor2", ...],
                "summary": "overall summary"
            }}
            """

            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.5,
                response_format={"type": "json_object"}
            )

            result = json.loads(response.choices[0].message.content)
            return result

        except Exception as e:
            logger.error(f"Error getting product recommendation: {str(e)}")
            return {
                "recommendations": [],
                "factors": [],
                "summary": "Unable to generate recommendations at this time."
            }

    async def explain_comparison(
        self,
        product1: Dict[str, Any],
        product2: Dict[str, Any]
    ) -> str:
        """
        Generate natural language explanation of product comparison

        Args:
            product1: First product details
            product2: Second product details

        Returns:
            Comparison explanation
        """
        try:
            prompt = f"""
            Compare these two products and provide a clear, concise explanation:

            Product 1: {json.dumps(product1, indent=2)}
            Product 2: {json.dumps(product2, indent=2)}

            Highlight:
            - Key differences
            - Advantages of each
            - Which might be better for different use cases

            Keep the explanation under 200 words.
            """

            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=300
            )

            return response.choices[0].message.content

        except Exception as e:
            logger.error(f"Error explaining comparison: {str(e)}")
            return "Unable to generate comparison at this time."

    def _format_context(self, context: Dict[str, Any]) -> str:
        """Format context information for the AI"""
        context_parts = []

        if "user_preferences" in context:
            context_parts.append(f"User Preferences: {json.dumps(context['user_preferences'])}")

        if "current_products" in context:
            context_parts.append(f"Currently Viewing: {len(context['current_products'])} products")

        if "search_query" in context:
            context_parts.append(f"Current Search: {context['search_query']}")

        return "\n".join(context_parts)

    def _format_products(self, products: List[Dict[str, Any]]) -> str:
        """Format products list for the AI"""
        formatted = []
        for i, product in enumerate(products[:10], 1):  # Limit to 10 products
            formatted.append(
                f"{i}. {product.get('name', 'Unknown')} - "
                f"${product.get('price', 0):.2f} - "
                f"{product.get('description', '')[:100]}"
            )
        return "\n".join(formatted)

    def clear_conversation(self, session_id: str):
        """Clear conversation history for a session"""
        if session_id in self.conversation_history:
            del self.conversation_history[session_id]
            logger.info(f"Cleared conversation for session {session_id}")

    async def generate_search_suggestions(
        self,
        partial_query: str,
        industry: Optional[str] = None
    ) -> List[str]:
        """
        Generate search suggestions based on partial query

        Args:
            partial_query: User's partial search input
            industry: Optional industry filter

        Returns:
            List of suggested queries
        """
        try:
            industry_context = f" in the {industry} industry" if industry else ""

            prompt = f"""
            Generate 5 relevant search query suggestions for a user who typed: "{partial_query}"{industry_context}

            Return as JSON array of strings.
            """

            response = await self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You help users refine their search queries."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=100
            )

            suggestions = json.loads(response.choices[0].message.content)
            return suggestions if isinstance(suggestions, list) else []

        except Exception as e:
            logger.error(f"Error generating suggestions: {str(e)}")
            return []
