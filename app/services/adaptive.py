
import re

from app.services.evaluation import evaluate_answer
from app.services.llm import ask_llm


async def adaptive_learning(
    lesson: str,
    check_question: str,
    learner_answer: str
):

    # Step 1: Evaluate learner's answer
    result = await evaluate_answer(
        lesson=lesson,
        check_question=check_question,
        learner_answer=learner_answer
    )

    evaluation = result["evaluation"]

    # Step 2: Extract the evaluation result
    match = re.search(
        r"^\s*RESULT\s*:\s*(Correct|Partially Correct|Incorrect)\s*$",
        evaluation,
        re.IGNORECASE | re.MULTILINE
    )

    evaluation_status = (
        match.group(1).strip().lower()
        if match
        else None
    )

    # Step 3: Decide the next learning action
    if evaluation_status == "correct":
        return {
            "evaluation": evaluation,
            "next_action": "move_forward",
            "reteaching": None
        }

    # Step 4: Reteach if answer is incomplete,
    # incorrect, or evaluation format is invalid
    reteach_prompt = f"""
You are an adaptive AI tutor.

The learner did not fully demonstrate understanding
of the previous lesson.

PREVIOUS LESSON:
{lesson}

QUESTION:
{check_question}

LEARNER'S ANSWER:
{learner_answer}

EVALUATION:
{evaluation}

Your task:
1. Explain the concept differently from the previous lesson.
2. Use simpler language.
3. Include a different practical example.
4. Ask exactly one new question.
5. Avoid simply repeating the previous explanation.
6. Do not introduce unsupported facts.

Use this format:

NEW EXPLANATION:
Your explanation.

NEW CHECK QUESTION:
One new question.
"""

    # Step 5: Generate reteaching
    reteaching = await ask_llm(reteach_prompt)

    return {
        "evaluation": evaluation,
        "next_action": "reteach",
        "reteaching": reteaching
    }
