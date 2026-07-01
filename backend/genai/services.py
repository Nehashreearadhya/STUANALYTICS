import logging
import requests
from abc import ABC, abstractmethod
from typing import Optional

from django.conf import settings

logger = logging.getLogger(__name__)


class LLMProvider(ABC):
    """Abstract base class for LLM providers."""

    @abstractmethod
    def generate(self, prompt: str, system_prompt: Optional[str] = None,
                 max_tokens: int = 1000, temperature: float = 0.7) -> str:
        pass

    @abstractmethod
    def get_name(self) -> str:
        pass


class OpenAIProvider(LLMProvider):
    """OpenAI GPT integration provider."""

    API_URL = 'https://api.openai.com/v1/chat/completions'

    def __init__(self):
        self.api_key = settings.OPENAI_API_KEY
        self.model = 'gpt-4'

    def generate(self, prompt: str, system_prompt: Optional[str] = None,
                 max_tokens: int = 1000, temperature: float = 0.7) -> str:
        if not self.api_key:
            raise ValueError("OpenAI API key not configured.")

        messages = []
        if system_prompt:
            messages.append({'role': 'system', 'content': system_prompt})
        messages.append({'role': 'user', 'content': prompt})

        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json',
        }
        payload = {
            'model': self.model,
            'messages': messages,
            'max_tokens': max_tokens,
            'temperature': temperature,
        }

        try:
            response = requests.post(
                self.API_URL, json=payload, headers=headers, timeout=60
            )
            response.raise_for_status()
            return response.json()['choices'][0]['message']['content']
        except requests.RequestException as e:
            logger.error(f"OpenAI API error: {e}")
            raise

    def get_name(self) -> str:
        return 'OpenAI'


class AnthropicProvider(LLMProvider):
    """Anthropic Claude integration provider."""

    API_URL = 'https://api.anthropic.com/v1/messages'

    def __init__(self):
        self.api_key = settings.ANTHROPIC_API_KEY
        self.model = 'claude-3-sonnet-20240229'

    def generate(self, prompt: str, system_prompt: Optional[str] = None,
                 max_tokens: int = 1000, temperature: float = 0.7) -> str:
        if not self.api_key:
            raise ValueError("Anthropic API key not configured.")

        headers = {
            'x-api-key': self.api_key,
            'anthropic-version': '2023-06-01',
            'Content-Type': 'application/json',
        }
        payload = {
            'model': self.model,
            'max_tokens': max_tokens,
            'temperature': temperature,
            'messages': [{'role': 'user', 'content': prompt}],
        }
        if system_prompt:
            payload['system'] = system_prompt

        try:
            response = requests.post(
                self.API_URL, json=payload, headers=headers, timeout=60
            )
            response.raise_for_status()
            return response.json()['content'][0]['text']
        except requests.RequestException as e:
            logger.error(f"Anthropic API error: {e}")
            raise

    def get_name(self) -> str:
        return 'Anthropic'


class GenAIService:
    """Reusable GenAI service class that wraps multiple LLM providers.

    Usage:
        service = GenAIService()
        service.set_provider('openai')
        result = service.generate_report_card_summary(student_data)
    """

    PROVIDERS = {
        'openai': OpenAIProvider,
        'anthropic': AnthropicProvider,
    }

    def __init__(self, provider_name: str = 'openai'):
        self._provider_name = provider_name
        self._provider: Optional[LLMProvider] = None
        self.set_provider(provider_name)

    def set_provider(self, provider_name: str):
        """Switch the active LLM provider."""
        if provider_name not in self.PROVIDERS:
            raise ValueError(f"Unknown provider: {provider_name}. Available: {list(self.PROVIDERS.keys())}")
        self._provider_name = provider_name
        self._provider = self.PROVIDERS[provider_name]()

    def generate(self, prompt: str, system_prompt: Optional[str] = None,
                 max_tokens: int = 1000, temperature: float = 0.7) -> str:
        """Generate text using the active LLM provider."""
        if self._provider is None:
            raise RuntimeError("No LLM provider configured. Call set_provider() first.")
        return self._provider.generate(prompt, system_prompt, max_tokens, temperature)

    def generate_report_card_summary(self, student_name: str, grades: list,
                                      attendance_rate: float, gpa: float) -> str:
        """Generate an automated report card summary for a student."""
        grade_details = "\n".join(
            [f"- {g['course']}: {g['grade']} ({g['score']}%)" for g in grades]
        )

        prompt = f"""Generate a concise, professional report card summary for the following student:

Student Name: {student_name}
GPA: {gpa}
Attendance Rate: {attendance_rate}%

Grades:
{grade_details}

Please provide:
1. An overall academic performance assessment
2. Strengths and areas for improvement
3. Recommendations for next semester
"""

        system_prompt = (
            "You are an experienced academic counselor writing professional report card summaries. "
            "Be constructive, specific, and encouraging while being honest about areas needing improvement."
        )

        return self.generate(prompt, system_prompt, max_tokens=800, temperature=0.5)

    def generate_study_recommendations(self, student_name: str, weak_subjects: list,
                                       learning_style: str, available_hours: int = 5) -> str:
        """Generate personalized study recommendations based on student weak points."""
        weak_subjects_text = "\n".join(
            [f"- {s['subject']}: Current score {s['score']}%, struggling with {s['topics']}" for s in weak_subjects]
        )

        prompt = f"""Create personalized study recommendations for the following student:

Student Name: {student_name}
Learning Style: {learning_style}
Available Study Hours Per Week: {available_hours}

Weak Subjects:
{weak_subjects_text}

Please provide:
1. A weekly study schedule
2. Specific study techniques for their learning style
3. Recommended resources for each weak subject
4. Goal milestones for improvement
"""

        system_prompt = (
            "You are an expert educational consultant who creates personalized study plans. "
            "Tailor recommendations to the student's learning style and be specific and actionable."
        )

        return self.generate(prompt, system_prompt, max_tokens=1000, temperature=0.6)
