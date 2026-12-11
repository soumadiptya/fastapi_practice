from pydantic import BaseModel, FiniteFloat, Field, EmailStr, field_validator, model_validator, computed_field
from typing import List, Dict, Optional, Annotated
import numpy as np

class Patient(BaseModel):
    name: Annotated[str, Field(max_length=50, title='Name of the patient', description='Provide patient name. Max=50 characters')]
    age: Annotated[int, Field(ge=0, strict=True)]
    income: FiniteFloat = Field(ge=0)
    weight: float = Field(gt=0)
    married: Annotated[bool, Field(default=None, description='Marital status. Only allows booleans')]
    allergies: Optional[List[str]] = Field(default_factory=list)
    contact_info: Dict[str, str]
    email_id: EmailStr
    height: Annotated[float, Field(strict=True, ge=0, le=3, description='height in metres')]

    @field_validator('email_id')
    @classmethod
    def email_validator(cls, value):
        valid_domains = ['hdfc.com', 'gmail.com']
        domain_name = value.split("@")[-1]
        if domain_name not in valid_domains:
            raise ValueError("Not a valid domain")
        return value

    @field_validator('name')
    @classmethod
    def transform_name(cls, value):
        return value.upper()

    @model_validator(mode='after')
    def validate_emergency_contact(self):
        if self.age > 60 and 'emergency' not in self.contact_info:
            raise ValueError("Patients older than 60 must provide emergency contact details")
        return self

    @computed_field(alias='calc_bmi')
    @property
    def bmi(self) -> float:
        bmi = self.weight/self.height**2
        return round(bmi,2)


patient_info = {'name': 'Soumadiptya Chakraborty', 'age':36, 'income':0, 'weight':67, 'married':True, 
                'contact_info': {'phone_no':"8444053717"}, 'email_id': "soumadiptya@gmail.com", "height": 1.64}

patient_1 = Patient(**patient_info)

def insert_patient_data(patient:Patient):
    print(patient.name, patient.age, patient.income, patient.weight, patient.married, patient.allergies, 
          patient.contact_info, patient.email_id, patient.bmi)
    print("Inserted")

insert_patient_data(patient=patient_1)