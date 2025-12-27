from pydantic import BaseModel
from typing import List

class MCQ(BaseModel):
    question: str
    options: List[str]
    correct_answer: str

class Quiz(BaseModel):
    topic: str
    questions: List[MCQ]
