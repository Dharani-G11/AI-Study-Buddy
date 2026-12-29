import asyncio

from app.services.rag import answer_question


async def main():

    result = await answer_question(
        question="What is FastAPI?",
        user_id=1
    )

    print("\nAI ANSWER:")
    print(result["answer"])

    print("\nSOURCE PAGES:")
    print(result["sources"])


if __name__ == "__main__":
    asyncio.run(main())