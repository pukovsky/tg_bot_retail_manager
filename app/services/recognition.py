from sqlalchemy.orm import sessionmaker

from app.schemas.recognition import OrderRecognitionResult
from app.services.ai_client import GeminiClient
from app.models.order_recognition_result import (
    OrderRecognitionResult as OrderRecognitionResultModel,
)


def build_recognition_prompt(
    messages: list[str],
    catalog: dict,
) -> str:
    order_text = "\n".join(f"- {message}" for message in messages)

    return f"""
You are an assistant that recognizes products in customer orders.

Your task is to extract all requested products from the customer's messages
and match them with the provided catalog.

CUSTOMER ORDER:
{order_text}

AVAILABLE PRODUCTS:
{catalog["products"]}

AVAILABLE UNITS:
{catalog["units"]}

RULES:
1. Use only product IDs from the available products catalog.
2. Use only unit IDs from the available units catalog.
3. Never invent product IDs or unit IDs.
4. If a product cannot be matched confidently, add it to unrecognized_items.
5. If a measurement unit is missing or ambiguous, add the item to unrecognized_items.
6. Extract the requested quantity as a number.
7. Do not duplicate products mentioned multiple times unless the customer clearly requests separate positions.
8. Preserve the original product description in unrecognized_items.
9. Do not add products that the customer did not request.

Return the result strictly according to the provided response schema.
"""


async def recognize_order(
    messages: list[str],
    catalog: dict,
    gemini_client: GeminiClient,
) -> OrderRecognitionResult:
    prompt = build_recognition_prompt(
        messages=messages,
        catalog=catalog,
    )

    result = await gemini_client.generate_structured_content(
        prompt=prompt,
        response_schema=OrderRecognitionResult,
    )

    return result


def save_recognition_result(
    session_factory: sessionmaker,
    order_id: int,
    result: OrderRecognitionResult,
) -> None:
    with session_factory() as session:
        recognition_result = OrderRecognitionResultModel(
            order_id=order_id,
            recognized_items=[item.model_dump(mode="json") for item in result.items],
            unrecognized_items=[
                item.model_dump(mode="json") for item in result.unrecognized_items
            ],
        )

        session.add(recognition_result)
        session.commit()
