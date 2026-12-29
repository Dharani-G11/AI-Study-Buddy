
from app.services.search import search_similar_chunks

queries = [
    "What is FastAPI and how does it work?",
    "Explain quantum computing and quantum entanglement."
]

for question in queries:
    print("\nQUESTION:", question)

    results = search_similar_chunks(
        question=question,
        user_id=1,
        limit=5
    )

    for result in results:
        print(
            f"Page: {result['page_number']} | "
            f"Distance: {result['distance']:.4f}"
        )
