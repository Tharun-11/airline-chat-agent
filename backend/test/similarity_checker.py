import json
from groq import Groq
from dotenv import load_dotenv
load_dotenv()

def check_similarity(expected: str, generated: str) -> int:
    """
    Compare expected and generated answers using Llama3 LLM

    Args:
        expected (str): Reference/ground truth answer
        generated (str): Generated answer to evaluate

    Returns:
        dict: Similarity assessment with detailed metrics
    """
    client = Groq()

    prompt = f"""Evaluate the similarity between two answers:

Expected Answer: {expected}
Generated Answer: {generated}

Generate a single number between 0 and 100 indicating the similarity. Where 100 means the answers are identical.
In the output, produce only the number, nothing else.
"""

    response = client.chat.completions.create(
        model="llama3-70b-8192",
        messages=[
            {
                "role": "system",
                "content": "You are an expert in natural language comparison and evaluation."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    # Parse JSON response
    try:
        similarity_result = int(response.choices[0].message.content)
        return similarity_result
    except Exception as e:
        return -1


# Usage example
if __name__ == "__main__":
    expected_answer = "Passengers can check in online 24 hours before flight departure using the airline's website or mobile app."
    generated_answer = "Online check-in is available through the airline's digital platforms starting a day before the flight."

    similarity = check_similarity(expected_answer, generated_answer)
    print(similarity)