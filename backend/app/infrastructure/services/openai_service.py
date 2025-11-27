import logging
from typing import Any

from openai import AsyncOpenAI


class OpenAIService:
    def __init__(self, api_key: str | None = None, logger: logging.Logger | None = None):
        self.client = AsyncOpenAI(api_key=api_key) if api_key else None
        self.logger = logger or logging.getLogger(__name__)

    async def analyze_sentiment(self, text: str) -> dict[str, Any]:
        self.logger.debug("Analyzing sentiment", extra={"extra_data": {"text": text}})

        risky_keywords = ["gambling", "crypto", "speculation", "betting", "casino"]

        text_lower = text.lower()
        found_keywords = [kw for kw in risky_keywords if kw.lower() in text_lower]

        if found_keywords:
            self.logger.warning(
                "Risky keywords detected",
                extra={"extra_data": {"keywords": found_keywords, "text": text}},
            )
            return {
                "status": "failed",
                "output": {
                    "found_keywords": found_keywords,
                    "loan_purpose": text,
                },
                "message": f"Risky keywords detected: {', '.join(found_keywords)}",
            }

        if self.client:
            try:
                self.logger.debug("Calling OpenAI API for sentiment analysis")
                response = await self.client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {
                            "role": "system",
                            "content": (
                                "You are a loan risk analyzer. Analyze the loan purpose "
                                "and determine if it contains risky or speculative activities. "
                                "Respond with 'RISKY' if the purpose is risky (gambling, crypto speculation, etc.) "
                                "or 'SAFE' if it's for legitimate purposes (home, education, business, etc.). "
                                "Only respond with one word: RISKY or SAFE."
                            ),
                        },
                        {
                            "role": "user",
                            "content": f"Loan purpose: {text}",
                        },
                    ],
                    max_tokens=10,
                    temperature=0,
                )

                content = response.choices[0].message.content
                if not content:
                    raise ValueError("OpenAI response content is None")
                analysis = content.strip().upper()

                if analysis == "RISKY":
                    self.logger.warning(
                        "OpenAI detected risky loan purpose",
                        extra={"extra_data": {"analysis": analysis, "text": text}},
                    )
                    return {
                        "status": "failed",
                        "output": {
                            "loan_purpose": text,
                            "analysis": analysis,
                        },
                        "message": "AI analysis detected risky loan purpose",
                    }
                else:
                    self.logger.debug(
                        "OpenAI analysis passed", extra={"extra_data": {"analysis": analysis}}
                    )
            except Exception as e:
                self.logger.error(
                    "OpenAI API call failed",
                    extra={"extra_data": {"error": str(e), "error_type": type(e).__name__}},
                    exc_info=True,
                )

        self.logger.debug("Sentiment analysis passed")
        return {
            "status": "passed",
            "output": {
                "loan_purpose": text,
            },
            "message": "No risky keywords or patterns detected",
        }
