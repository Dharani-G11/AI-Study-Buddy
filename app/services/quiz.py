
import re

from app.services.rag import answer_question
from app.services.llm import ask_llm


def validate_quiz(quiz: str) -> bool:
    """Validate quiz structure and duplicate options."""

    questions = re.split(
        r"(?im)^\s*\**QUESTION\s+\d+\s*:\**\s*$",
        quiz
    )

    questions = [
        q.strip() for q in questions[1:]
    ]

    if len(questions) != 5:
        print(f"Validation failed: Expected 5 questions, found {len(questions)}")
        return False

    for index, question in enumerate(questions, start=1):

        # Extract options
        options = re.findall(
            r"(?im)^\s*\**([A-D])\)\**\s*(.+?)\s*$",
            question
        )

        if len(options) != 4:
            print(f"Question {index}: Expected 4 options, found {len(options)}")
            return False

        option_dict = {
            label: text.strip()
            for label, text in options
        }

        if set(option_dict.keys()) != {"A", "B", "C", "D"}:
            print(f"Question {index}: Missing or duplicate option labels")
            return False

        # Reject duplicate option text
        normalized_options = [
            re.sub(r"\s+", " ", text).strip().lower()
            for text in option_dict.values()
        ]

        if len(set(normalized_options)) != 4:
            print(f"Question {index}: Duplicate options found")
            return False

        # Extract correct answer
        answer_match = re.search(
            r"(?im)^\s*\**CORRECT ANSWER\s*:\**\s*([A-D])\)\s*(.+?)\s*$",
            question
        )

        if not answer_match:
            print(f"Question {index}: Correct answer declaration missing or invalid")
            return False

        answer_label = answer_match.group(1)
        answer_text = answer_match.group(2).strip()

        # Verify answer matches selected option
        if answer_text.lower() != option_dict[answer_label].lower():
            print(f"Question {index}: Correct answer does not match its option")
            return False

        # Check explanation
        explanations = re.findall(
            r"(?im)^\s*\**Explanation\s*:\**",
            question
        )

        if len(explanations) != 1:
            print(f"Question {index}: Expected one explanation, found {len(explanations)}")
            return False

    return True


async def generate_quiz(question: str, user_id: int):

    # Step 1: Retrieve relevant study material
    rag_result = await answer_question(
        question=question,
        user_id=user_id
    )

    # Step 2: Check relevant material
    if not rag_result["sources"]:
        return {
            "quiz": "No relevant information found in your notes.",
            "sources": []
        }

    # Step 3: Prepare prompt
    prompt = f"""
You are an educational quiz generator.

Create exactly 5 multiple-choice questions using ONLY
the study material below.

RULES:
1. Exactly 5 questions.
2. Exactly 4 options: A, B, C, D.
3. Exactly ONE correct option per question.
4. All four options must be different.
5. Only one option may contain the correct answer.
6. Distractors must be plausible and incorrect.
7. Do not repeat options.
8. Do not invent facts.
9. Explanations must be accurate and supported.
10. Verify all calculations independently.
11. Avoid ambiguous questions.
12. Avoid repeating the same concept unnecessarily.

For chunk stride:
stride = chunk_size - overlap

For chunk_size 800 and overlap 100:
stride = 700.

STUDY MATERIAL:
{rag_result["answer"]}

OUTPUT FORMAT:

QUESTION 1:
Question text

A) Option
B) Option
C) Option
D) Option

CORRECT ANSWER: A) Option

Explanation: Explanation of the correct answer.

Repeat for exactly 5 questions.

Return only the quiz.
"""

    # Step 4: Generate quiz
    quiz = await ask_llm(prompt)

    # Step 5: Debug first generation
    print("\n========== FIRST QUIZ ==========")
    print(quiz)

    first_valid = validate_quiz(quiz)

    print("\nFIRST QUIZ VALID:", first_valid)
    print("================================\n")

    # Step 6: Retry once if invalid
    if not first_valid:

        retry_prompt = prompt + """

Your previous output failed validation.

Generate a completely new quiz.

Ensure:
- Exactly 5 questions.
- Exactly 4 unique options per question.
- Exactly one correct answer.
- Correct answer text exactly matches its option.
- Exactly one explanation per question.
- Follow the required output format.

Return only the quiz.
"""

        quiz = await ask_llm(retry_prompt)

        # Debug retry generation
        print("\n========== RETRY QUIZ ==========")
        print(quiz)

        retry_valid = validate_quiz(quiz)

        print("\nRETRY QUIZ VALID:", retry_valid)
        print("================================\n")

    else:
        retry_valid = True

    # Step 7: Final validation
    if not retry_valid:
        return {
            "quiz": "Quiz generation failed validation. Please try again.",
            "sources": rag_result["sources"]
        }

    # Step 8: Return quiz
    return {
        "quiz": quiz,
        "sources": rag_result["sources"]
    }
