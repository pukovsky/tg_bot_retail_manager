import asyncio

from app.db import SessionLocal
from app.services.catalog import get_active_catalog
from app.services.recognition import recognize_order
from app.services.ai_client import GeminiClient


async def main():
    with SessionLocal() as session:
        catalog = get_active_catalog(session)

    messages = [
        "Нужно 5 кг картошки",
        "И ещё 3 литра молока",
        "И 2 упаковки риса",
    ]

    gemini_client = GeminiClient()

    result = await recognize_order(
        messages=messages,
        catalog=catalog,
        gemini_client=gemini_client,
    )

    print("Recognized items:")
    for item in result.items:
        print(item.model_dump())

    print("Unrecognized items:")
    for item in result.unrecognized_items:
        print(item.model_dump())


if __name__ == "__main__":
    asyncio.run(main())
