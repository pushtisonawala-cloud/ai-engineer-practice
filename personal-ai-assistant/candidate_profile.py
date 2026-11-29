
from pydantic import BaseModel
from typing import List


class Experience(BaseModel):
    company: str
    role: str
    description: List[str]


class Project(BaseModel):
    name: str
    technologies: List[str]
    description: str


class CandidateProfile(BaseModel):
    name: str
    education: str
    skills: List[str]
    experience: List[Experience]
    projects: List[Project]
