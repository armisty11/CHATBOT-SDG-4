
"""Scholarship eligibility and requirements tools."""

from pydantic import BaseModel, ConfigDict, Field

from tools.retrieval import search_knowledge


class EligibilityCheckerInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    program_name: str = Field(
        description="Name of the scholarship or financial assistance program."
    )
    student_details: str = Field(
        description="Student's relevant qualifications, such as grade level, grades, income category, and chosen course."
    )


def check_eligibility(program_name: str, student_details: str):
    passages = search_knowledge(
        f"{program_name} eligibility qualifications GWA requirements income course",
        limit=8
    )

    return {
        "status": "retrieved" if passages else "insufficient_information",
        "program": program_name,
        "student_details": student_details,
        "evidence": passages,
        "instruction": (
            "Compare the student's details with the retrieved official "
            "criteria. Identify met, unmet, and unknown requirements. "
            "Do not guarantee eligibility or approval."
        )
    }


class RequirementsChecklistInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    program_name: str = Field(
        description="Name of the scholarship or financial assistance program."
    )


def generate_requirements_checklist(program_name: str):
    passages = search_knowledge(
        f"{program_name} documentary requirements application documents "
        "certificates forms identification",
        limit=8
    )

    return {
        "status": "retrieved" if passages else "insufficient_information",
        "program": program_name,
        "evidence": passages,
        "instruction": (
            "Create a checklist using only the retrieved requirements. "
            "Do not invent missing documents or requirements."
        )
    }