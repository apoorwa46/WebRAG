
from app.rag.llm_service import generate_answer

context = """
[S1]
Document: Machine learning
Section: Introduction
URL: https://en.wikipedia.org/wiki/Machine_learning

Machine learning is a field of study that gives computers
the ability to learn without being explicitly programmed.
It focuses on developing algorithms that can learn from
data and make predictions or decisions.
"""

question = "How do computers learn from data?"

print("QUESTION:")
print(question)

print("\nGENERATING ANSWER...\n")

answer = generate_answer(question, context)

print("ANSWER:")
print(answer)
