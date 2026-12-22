from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class FormData(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)


class Job(FormData):
    title: str = Field(min_length=1, max_length=100)
    description: str = Field(min_length=1, max_length=4000)


class Update(BaseModel):
    status: Literal["New", "Reviewed", "Interview"]


class Question(FormData):
    question: str = Field(min_length=1, max_length=400)
    use_ai: bool = False
