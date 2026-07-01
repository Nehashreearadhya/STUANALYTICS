import re
import logging

logger = logging.getLogger(__name__)


class SentimentAnalyzer:
    """Simple rule-based sentiment analysis for feedback text.

    In production, replace with a proper NLP model or API call.
    """

    POSITIVE_WORDS = {
        'excellent', 'great', 'amazing', 'wonderful', 'fantastic', 'outstanding',
        'superb', 'brilliant', 'helpful', 'informative', 'engaging', 'interesting',
        'clear', 'knowledgeable', 'supportive', 'recommend', 'love', 'best',
        'enjoyed', 'learned', 'valuable', 'inspiring', 'organized', 'interactive',
    }

    NEGATIVE_WORDS = {
        'bad', 'terrible', 'awful', 'poor', 'horrible', 'boring', 'confusing',
        'difficult', 'unclear', 'disorganized', 'unhelpful', 'waste', 'worst',
        'disappointing', 'frustrating', 'slow', 'outdated', 'unprofessional',
        'lack', 'missing', 'insufficient', 'useless', 'complicated',
    }

    INTENSIFIERS = {'very', 'extremely', 'highly', 'really', 'absolutely', 'incredibly'}
    NEGATORS = {'not', 'no', 'never', 'neither', 'nor', "don't", "doesn't", "didn't", "won't"}

    @classmethod
    def analyze(cls, text: str) -> dict:
        """Analyze sentiment of the given text.

        Returns:
            dict with 'sentiment' (positive/neutral/negative) and 'score' (0.0 to 1.0).
        """
        if not text or not text.strip():
            return {'sentiment': 'neutral', 'score': 0.5}

        words = re.findall(r'\b\w+\b', text.lower())
        if not words:
            return {'sentiment': 'neutral', 'score': 0.5}

        positive_count = 0
        negative_count = 0
        negate = False

        for i, word in enumerate(words):
            # Check for negation in the previous 2 words
            if word in cls.NEGATORS:
                negate = True
                continue

            # Check for intensifiers
            intensity = 1.0
            if i > 0 and words[i - 1] in cls.INTENSIFIERS:
                intensity = 1.5

            if word in cls.POSITIVE_WORDS:
                if negate:
                    negative_count += intensity
                    negate = False
                else:
                    positive_count += intensity
            elif word in cls.NEGATIVE_WORDS:
                if negate:
                    positive_count += intensity * 0.5  # Double negation = weak positive
                    negate = False
                else:
                    negative_count += intensity

            # Reset negation after a few words
            if negate and i > 0 and words[i - 1] not in cls.NEGATORS:
                negate = False

        total = positive_count + negative_count
        if total == 0:
            return {'sentiment': 'neutral', 'score': 0.5}

        score = positive_count / total

        if score > 0.6:
            sentiment = 'positive'
        elif score < 0.4:
            sentiment = 'negative'
        else:
            sentiment = 'neutral'

        return {'sentiment': sentiment, 'score': round(score, 3)}
