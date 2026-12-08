from pydantic import BaseModel
from google import genai
from google.genai import types

from app.config import settings


class GeminiClient:
    def __init__(self):
        self.client = genai.Client(api_key=settings.gemini_api_key.get_secret_value())
        self.model = settings.gemini_model

    async def generate_content(self, prompt: str) -> str:
        response = await self.client.aio.models.generate_content(
            model=self.model,
            contents=prompt,
        )

        return response.text

    async def generate_structured_content(
        self,
        prompt: str,
        response_schema: type[BaseModel],
    ) -> BaseModel:
        response = await self.client.aio.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=response_schema,
                temperature=0,
            ),
        )

        if response.parsed is not None:
            return response_schema.model_validate(response.parsed)

        return response_schema.model_validate_json(response.text)
