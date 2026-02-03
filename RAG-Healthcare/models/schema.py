from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class single_prompt(BaseModel):
    prompt: str

class dual_prompt(BaseModel):
    prompt1: str
    prompt2: str

class two_input(BaseModel):
    a: str
    b:str

class Patients_visiting(BaseModel):
    patient_name: str
    intime: datetime
    outtime: Optional[datetime] = None

class Patients(BaseModel):
    patient_name: str
    prescription: str
    insurance: bool = False









