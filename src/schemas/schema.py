# src/schemas/schema.py

from typing import List
from pydantic import BaseModel


class SolutionFile(BaseModel):
    filename: str
    changes: List[str]


class StoredSolution(BaseModel):
    errors: List[str]
    solutions: List[SolutionFile]
