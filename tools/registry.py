"""Declare each callable tool once. Its schema also validates incoming arguments."""

from dataclasses import dataclass
from typing import Callable

from pydantic import BaseModel, ConfigDict, Field


@dataclass(frozen=True)
class Tool:
    description: str
    inputs: type[BaseModel]
    run: Callable

    def declaration(self, name):
        return {
            "name": name,
            "description": self.description,
            "parameters": self.inputs.model_json_schema(),
        }



from tools.retrieval import search
from tools.study import plan_study, calculate_score, generate_quiz

class Inputs(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

class SearchInput(Inputs):
    query: str = Field(min_length=2, max_length=300)

class PlanInput(Inputs):
    subject: str = Field(min_length=2, max_length=100)
    days: int = Field(ge=1, le=14)
    minutes_per_day: int = Field(ge=10, le=240)

class ScoreInput(Inputs):
    correct: int = Field(ge=0, le=10000)
    total: int = Field(ge=1, le=10000)

class QuizInput(Inputs):
    topic: str = Field(min_length=2, max_length=100)
    count: int = Field(default=3, ge=1, le=5)

TOOLS = {
    "search_knowledge": Tool("Retrieve relevant passages extracted from authentic educational PDFs, with source document, publisher, original PDF page and citation IDs; use before explaining factual course topics. Empty results mean insufficient evidence.", SearchInput, search),
    "plan_study": Tool("Build a daily study plan from a subject, number of days (1–14), and minutes per day (10–240). Ask for missing inputs; use remembered preferences when relevant.", PlanInput, plan_study),
    "calculate_score": Tool("Calculate a raw practice percentage from correct answers and total items, not an official school grade. Ask for missing inputs.", ScoreInput, calculate_score),
    "generate_quiz": Tool("Retrieve up to five separately authored source-aligned practice multiple-choice questions with answers for a topic. Do not claim it has questions if none are found.", QuizInput, generate_quiz),
}
