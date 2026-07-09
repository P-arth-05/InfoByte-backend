"""
question_answering.py

Phase 6

Question Answering Service

Uses an extractive Question Answering model
to answer natural language questions using
the context retrieved by retriever.py.

Pipeline

Question
    ↓
Retriever
    ↓
Relevant Context
    ↓
RoBERTa QA Model
    ↓
Answer
"""

from transformers import pipeline

from app.services.retriever import retrieve_context


# =====================================================
# Configuration
# =====================================================

QA_MODEL = "deepset/roberta-base-squad2"

MIN_CONFIDENCE = 0.20


# =====================================================
# Load QA Model
# =====================================================

print("\nLoading Question Answering Model...")

qa_pipeline = pipeline(

    task="question-answering",

    model=QA_MODEL

)

print("Question Answering Model Loaded.")


# =====================================================
# Answer Extraction
# =====================================================

def extract_answer(
    question: str,
    context: str
) -> dict:
    """
    Extract the answer from the supplied
    context using the QA model.

    Returns

    {
        "answer": "...",
        "confidence": ...
    }
    """

    if not context.strip():

        return {

            "answer": "",

            "confidence": 0.0

        }

    try:

        result = qa_pipeline(

            question=question,

            context=context

        )

        return {

            "answer": result["answer"],

            "confidence": round(

                float(result["score"]),

                4

            )

        }

    except Exception as error:

        print(error)

        return {

            "answer": "",

            "confidence": 0.0

        }


# =====================================================
# Confidence Check
# =====================================================

def validate_answer(
    answer: dict
) -> dict:
    """
    Reject answers with very
    low confidence.
    """

    if answer["confidence"] < MIN_CONFIDENCE:

        return {

            "answer": "I couldn't confidently answer that question from this article.",

            "confidence": answer["confidence"]

        }

    return answer
# =====================================================
# Answer Question
# =====================================================

def answer_question(
    question: str,
    sections: list[dict]
) -> dict:
    """
    Answer a user's question using the
    most relevant article sections.

    Parameters
    ----------
    question : str

    sections : list

    Returns
    -------

    {

        "question": "...",

        "answer": "...",

        "confidence": ...,

        "context": "...",

        "retrieved_sections": [...]

    }
    """

    print("\n========================")
    print("QUESTION ANSWERING")
    print("========================")

    # -----------------------------------------
    # Retrieve the most relevant context
    # -----------------------------------------

    retrieval_result = retrieve_context(

        question,

        sections

    )

    context = retrieval_result["context"]

    retrieved_sections = retrieval_result["sections"]

    if not context:

        print("No context retrieved.\n")

        return {

            "question": question,

            "answer": "No relevant information found.",

            "confidence": 0.0,

            "context": "",

            "retrieved_sections": []

        }

    print("\nRetrieved Context Ready.")

    # -----------------------------------------
    # Run QA Model
    # -----------------------------------------

    answer = extract_answer(

        question,

        context

    )

    answer = validate_answer(

        answer

    )

    print("\nAnswer Generated.")

    print(

        f"Confidence : {answer['confidence']}"

    )

    # -----------------------------------------
    # Final Response
    # -----------------------------------------

    return {

        "question": question,

        "answer": answer["answer"],

        "confidence": answer["confidence"],

        "context": context,

        "retrieved_sections": retrieved_sections

    }
# =====================================================
# Standalone Testing
# =====================================================

if __name__ == "__main__":

    sample_sections = [

        {

            "heading": "History",

            "text": """
Python was created by Guido van Rossum.
Development started during the late 1980s.
Python was first released in 1991.
Python was influenced by the ABC programming language.
"""

        },

        {

            "heading": "Applications",

            "text": """
Python is widely used for web development,
machine learning,
artificial intelligence,
automation,
cybersecurity,
cloud computing,
scientific computing,
and data analysis.
"""

        },

        {

            "heading": "Syntax",

            "text": """
Python emphasizes readability.
Indentation defines code blocks.
Python supports procedural,
object-oriented,
and functional programming paradigms.
"""

        }

    ]

    question = "Who created Python?"

    result = answer_question(

        question,

        sample_sections

    )

    print("\n========================")
    print("QUESTION")
    print("========================")

    print(result["question"])

    print("\n========================")
    print("ANSWER")
    print("========================")

    print(result["answer"])

    print("\n========================")
    print("CONFIDENCE")
    print("========================")

    print(result["confidence"])

    print("\n========================")
    print("RETRIEVED SECTIONS")
    print("========================")

    for index, section in enumerate(

        result["retrieved_sections"],

        start=1

    ):

        print(f"\nSection {index}")

        print(

            "Heading :",

            section["heading"]

        )

        print(

            "Similarity :",

            section["semantic_score"]

        )

    print("\n========================")
    print("CONTEXT PASSED TO QA MODEL")
    print("========================\n")

    print(result["context"])