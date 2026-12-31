 
from airline_chatbot import RAGAnswerTool
from similarity_checker import check_similarity


def test_functional():
    rag_tool = RAGAnswerTool()
    test_cases = [
        {
            "question": "I booked my flight 3 hours back, if I cancel right now, will I get a refund?",
            "expected_answer": "Yes, you are eligible for a refund since you booked your flight within the 24 hour window."
        },
        {
            "question": "I booked my flight 5 days back, if I cancel right now, will I get a refund?",
            "expected_answer": "No, you will not be eligible for a refund since you booked your flight 5 days ago, which is beyond the 24-hour window. However, you can contact Air Canada Reservations to cancel your current reservation and retain the value of your ticket for future travel, subject to certain conditions."
        },
        {
            "question": "Do I have to pay a fee to change my flight with Air Canada?",
            "expected_answer": "Change or cancellation fees may apply based on the type of ticket purchased. It's important to review the fare rules associated with your ticket to understand any applicable fees."
        }
    ]

    results = []
    for index, test in enumerate(test_cases):
        question = test["question"]
        expected = test["expected_answer"]
        response = rag_tool.get_answer(question)
        similarity_score = check_similarity(expected, response['answer'])

        if similarity_score >= 80:
            print(f"Test case {index + 1}: PASSED!")
        else:
            print(f"Test case {index+1}: FAILED!")
            print(f"Expected answer: {expected}")
            print(f"Generated answer: {response['answer']}")
            print(f"Comparison report: {similarity_score}")


if __name__ == "__main__":
    test_functional()