from app.services.query_service import understand_question

questions = [
    "countries",
    "least populated country",
    "most populated countries",
    "show top 5 countries",
    "what is India's population?",
    "languages",
    "languages spoken in Maharashtra",
    "show top 5 languages",
    "what is the weather today?",
]

for question in questions:
    print("\nQuestion:", question)
    print(understand_question(question).model_dump())
