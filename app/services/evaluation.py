
from app.services.llm import ask_llm


async def evaluate_answer(
    lesson: str,
    check_question: str,
    learner_answer: str
):
    prompt = f"""
You are an AI tutor evaluating a student's understanding.

LESSON:
{lesson}

QUESTION:
{check_question}

STUDENT ANSWER:
{learner_answer}

Evaluate the answer carefully.

Choose exactly ONE result:
Correct
Partially Correct
Incorrect

Give a score from 0 to 100.

Use this exact format:

RESULT:
[One result only]

SCORE:
[Number from 0 to 100]

FEEDBACK:
[Explain what the student understood and any mistakes]

IMPROVEMENT:
[What the student should improve]
"""

    evaluation = await ask_llm(prompt)

    return {"evaluation": evaluation}
