from datetime import datetime
from typing import Literal

from pydantic import BaseModel,EmailStr,Field, HttpUrl,ConfigDict

class CompetitorInput(BaseModel):
    name : str = Field(min_length=2,max_length=255)
    website: HttpUrl

class AnalysisCreate(BaseModel):
    company_name:str = Field(min_length=2, max_length=255)
    company_website: HttpUrl | None=None
    competitors: list[CompetitorInput] = Field(min_length=2,max_length=2)
    priorities:list[
        Literal[
            "pricing",
            "features",
            "positioning",
            "target_customers",
            "marketing"
        ]
    ] = Field(default_factory=list)
    recipient_email : EmailStr


class AnalysisResponse(BaseModel):
    id: int
    company_name : str
    company_website:str|None
    competitor_one:str
    competitor_two : str
    recipient_email:EmailStr
    priorities:list[str]|None
    status : str
    error_message : str|None
    created_at:datetime|None
    model_config = ConfigDict(from_attributes=True)
