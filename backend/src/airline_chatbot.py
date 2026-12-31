import chromadb
import os
from groq import Groq
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

BACKEND_DIR = Path(__file__).resolve().parents[1]


class RAGAnswerTool:
    def __init__(
            self,
            persist_directory=None,
            collection_name='airline_faqs',
            model_name=None
    ):
        if persist_directory is None:
            persist_directory = str(BACKEND_DIR / 'chroma_storage')
        if model_name is None:
            model_name = os.getenv('GROQ_MODEL', 'openai/gpt-oss-20b')

        # Initialize ChromaDB client
        self.chroma_client = chromadb.PersistentClient(path=persist_directory)
        self.collection = self.chroma_client.get_collection(name=collection_name)

        # Initialize embedding model
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')

        # Initialize Groq client
        self.groq_client = Groq()
        self.model_name = model_name

    def retrieve_context(self, query, top_k=3):
        """Retrieve most relevant context for a given query"""
        query_embedding = self.embedding_model.encode([query])[0].tolist()

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )

        return results

    def get_answer(self, query, use_gen_ai=True, confidence_threshold=0.7):
        """
        Retrieve and generate an answer for a given query

        Args:
            query (str): User's input query
            use_gen_ai (bool): Whether to use generative AI for answer synthesis
            confidence_threshold (float): Minimum confidence for direct retrieval

        Returns:
            dict: Answer details with source and confidence
        """
        # Retrieve context
        context = self.retrieve_context(query)

        # Direct retrieval if high confidence
        if not use_gen_ai:
            return {
                'answer': context['metadatas'][0][0]['answer'],
                'source_question': context['documents'][0][0],
            }

        # Prepare context for generative AI
        context_str = "\n".join([
            f"Question: {q}\nAnswer: {meta['answer']}"
            for q, meta in zip(context['documents'][0], context['metadatas'][0])
        ])

        # Generate response using Groq
        prompt = f"""You are a helpful airline FAQ assistant. 
        Use the following context to answer the user's query precisely:

        Context:
        {context_str}

        User Query: {query}

        Provide a concise, direct answer based on the context.
        If the question is not related to airlines simply respond "Sorry, I can not answer that question" without any additional information.
"""

        chat_completion = self.groq_client.chat.completions.create(
            model=self.model_name,
            messages=[
                {"role": "system", "content": "You are a precise airline FAQ assistant."},
                {"role": "user", "content": prompt}
            ]
        )

        return {
            'answer': chat_completion.choices[0].message.content,
            'source_questions': context['documents'][0],
        }


# Usage example
if __name__ == "__main__":
    rag_tool = RAGAnswerTool()

    # Example queries
    queries = [
        "I booked a flight 3 hours ago, if I cancel now do I get refund?",
        "what policy you have to modify my flight booking?",
        "I booked my flight 5 days back, if I cancel right now, will I get a refund?",
        "Give me a formula to make a detergent",
        "Who will win the next election in canada?"
    ]

    for query in queries:
        result = rag_tool.get_answer(query)
        print(f"Query: {query}")
        print(f"Answer: {result['answer']}")
        print("---")