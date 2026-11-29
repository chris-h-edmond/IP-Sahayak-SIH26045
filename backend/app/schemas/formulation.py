from pydantic import BaseModel, Field
from app.schemas.citation import Citation


class FormulationRequest(BaseModel):
    formulation_name: str | None = None
    ingredients: list[str] = Field(default_factory=list)
    botanical_names: list[str] = Field(default_factory=list)
    proportions: list[str] = Field(default_factory=list)
    dosage_form: str | None = None
    intended_use: str | None = None
    product_claims: str | None = None
    classical_reference: str | None = None
    manufacturing_details: str | None = None


class FormulationResponse(BaseModel):
    preliminary_category: str
    evidence_status: str
    reasoning: str
    missing_information: list[str]
    citations: list[Citation]
    disclaimer: str
