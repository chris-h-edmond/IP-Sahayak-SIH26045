from enum import StrEnum
from pydantic import BaseModel, ConfigDict


class Jurisdiction(StrEnum):
    INDIA = "INDIA"
    INTERNATIONAL = "INTERNATIONAL"
    AUTO = "AUTO"


class Language(StrEnum):
    ENGLISH = "ENGLISH"
    HINDI = "HINDI"
    AUTO = "AUTO"


class APIModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)
