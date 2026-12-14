"""Register the tools available to the scholarship chatbot."""

from dataclasses import dataclass
from typing import Callable

from pydantic import BaseModel, ConfigDict, Field

from tools.retrieval import (
    search_knowledge,
    find_scholarship_programs
)

from tools.scholarship_tools import (
    check_eligibility,
    generate_requirements_checklist,
    EligibilityCheckerInput,
    RequirementsChecklistInput,
)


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


class ScholarshipSearchInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    query: str = Field(
        description="The student's question about scholarships or financial assistance."
    )

    limit: int = Field(
        default=5,
        ge=1,
        le=10,
        description="Maximum number of relevant passages to return."
    )


class ProgramFinderInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    query: str = Field(
        description=(
            "A question asking to find or list scholarship and financial "
            "assistance programs, including programs for incoming freshmen, "
            "Grade 12 graduates, locations, courses, or other applicant groups."
        )
    )

    limit: int = Field(
        default=12,
        ge=1,
        le=12,
        description="Maximum number of program records to return."
    )


TOOLS: dict[str, Tool] = {

    "scholarship_knowledge_search": Tool(
        description=(
            "Search the scholarship knowledge base for detailed information "
            "about a specific program, including eligibility, benefits, "
            "requirements, deadlines, and application procedures."
        ),
        inputs=ScholarshipSearchInput,
        run=search_knowledge,
    ),

    "scholarship_program_finder": Tool(
        description=(
            "Search across distinct scholarship and financial assistance "
            "program records in the knowledge base. Use this when students "
            "ask for lists of programs, all relevant opportunities, "
            "incoming freshman scholarships, programs by location, or "
            "programs matching a particular applicant group. This tool "
            "helps identify multiple program records instead of returning "
            "only a few matching PDF pages."
        ),
        inputs=ProgramFinderInput,
        run=find_scholarship_programs,
    ),

    "eligibility_checker": Tool(
        description=(
            "Evaluate a student's provided qualifications against the "
            "official eligibility criteria retrieved from the knowledge base."
        ),
        inputs=EligibilityCheckerInput,
        run=check_eligibility,
    ),

    "requirements_checklist_generator": Tool(
        description=(
            "Organize the official application requirements for a selected "
            "scholarship into a checklist."
        ),
        inputs=RequirementsChecklistInput,
        run=generate_requirements_checklist,
    ),
}