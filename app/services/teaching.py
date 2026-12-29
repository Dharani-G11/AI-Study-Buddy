
import re

from app.services.rag import answer_question
from app.services.llm import ask_llm


async def generate_lesson(question: str, user_id: int):

    # Step 1: Retrieve relevant study material
    rag_result = await answer_question(
        question=question,
        user_id=user_id
    )

    if not rag_result["sources"]:
        return {
            "lesson": rag_result["answer"],
            "check_question": None,
            "sources": []
        }

    # Step 2: Prepare teaching prompt
    prompt = f"""
You are an adaptive AI tutor.

Teach the requested concept using ONLY
the provided study material.

RULES:
1. Use simple English.
2. Explain step by step.
3. Include one practical example.
4. Ask exactly ONE check question.
5. Do not introduce unsupported facts.
6. Keep the explanation technically accurate.
7. Do not repeat the check question inside the lesson.
8. Do not invent implementation details or examples
   that contradict the study material.

STUDY MATERIAL:
{rag_result["answer"]}

Return exactly this format:

LESSON:
Your explanation and practical example.

CHECK QUESTION:
One clear question to test the learner's understanding.

Do not include additional questions.
"""

    # Step 3: Generate lesson
    lesson = await ask_llm(prompt)

    # Step 4: Extract the check question
    check_question = None

    match = re.search(
        r"\*{0,2}CHECK QUESTION\*{0,2}\s*:\*{0,2}\s*(.*)",
        lesson,
        re.IGNORECASE | re.DOTALL
    )

    if match:
        check_question = match.group(1).strip()

        check_question = re.sub(
            r"^[\s*#-]+",
            "",
            check_question
        )

        if not check_question:
            check_question = None

    # Step 5: Return teaching result
    return {
        "lesson": lesson,
        "check_question": check_question,
        "sources": rag_result["sources"]
    }
