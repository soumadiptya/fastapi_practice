# First app for fast api
from fastapi import FastAPI, Path, HTTPException, Query
import json
from copy import deepcopy
from pydantic import BaseModel, Field, computed_field
from typing import Annotated, Literal, Optional
from fastapi.responses import JSONResponse

class Patient(BaseModel):
    patient_id: Annotated[str, Field(..., description='id of the patient', examples=['P001'])]
    name: Annotated[str, Field(..., max_length=50, title='Name of the patient',
                                description='Provide patient name. Max=50 characters')]
    age: Annotated[int, Field(..., ge=0, lt=120, strict=True)]
    weight: float = Field(..., gt=0, description='weight in kgs')
    height: Annotated[float, Field(..., strict=True, ge=0, le=3, description='height in metres')]
    gender: Annotated[Literal['M', 'F', 'other'], Field(..., description="Patient gender. Allowed values - M/F/other")]

    @computed_field
    @property
    def bmi(self) -> float:
        bmi = self.weight/self.height**2
        return round(bmi,2)

    @computed_field
    @property
    def category(self) -> str:
        if self.bmi < 18.5:
            return "Underweight"
        elif self.bmi < 25:
            return "Normal"
        elif self.bmi < 30:
            return "Overweight"
        else:
            return "Obsese"

class PatientUpdate(BaseModel):
    name: Annotated[Optional[str], Field(default=None)]
    age: Annotated[Optional[int], Field(default=None, gt=0)]
    weight: Annotated[Optional[float], Field(default=None, gt=0)]
    height: Annotated[Optional[float], Field(default=None, gt=0)]
    gender: Annotated[Optional[Literal['M', 'F', 'other']], Field(default=None)]


hello_app = FastAPI(description="A sample API")

with open("./data/patient_info.json", "rb") as file:
    patient_data = json.load(file)

def save_data(data):
    with open("./data/patient_info.json", "w") as file:
        json.dump(data, file, indent=2)

@hello_app.get("/")
def hello():
    return {"message": "Patient Management System API"}

@hello_app.get("/about")
def about():
    return {"custom_message": "Fully functional API to manage your patient records"}


@hello_app.get("/view")
def view():
    return {"Patient details": patient_data}

@hello_app.get('/patient/{patient_id}')
def view_patient(patient_id: str = Path(..., description="Patient ID in database", example="P001")):
    if not isinstance(patient_id, str):
        return {"error": f"Patient ID must be a string"}
    else:
        patient_details = patient_data.get(patient_id.upper(), None)
    if patient_details is None:
        raise HTTPException(status_code=404, detail="Patient details not found in database")
    else:
        return {"patient_details": patient_details}

@hello_app.get("/sort")
def sort_patients(sort_by: str = Query(default='height', description="Sort on the basis of height, weight or BMI"), 
                  order: str = Query(default='asc', description="Sort in ascending or descending order")):
    valid_fields = ['height', 'weight', 'bmi']
    if sort_by not in valid_fields:
        raise HTTPException(status_code=400, detail=f"Invalid sort by value. Select from: {valid_fields}")
    if order not in ['asc', 'desc']:
        raise HTTPException(status_code=400, detail=f"Invalid order for sorting. Select from: {['asc', 'desc']}")
    patient_data_copy = deepcopy(patient_data)

    # Sort by key
    sorted_patient_data = sorted(patient_data_copy.values(), key=lambda x: x.get(sort_by, 'height'), reverse=order=="desc")
    return sorted_patient_data

@hello_app.post("/create")
def create_patient(patient: Patient):
    # load existing patient data and validate if id already exists
    patient_id = patient.patient_id.upper()
    if patient_id in patient_data:
        raise HTTPException(status_code=400, detail="Patient already exists")
    # Create new patient data
    patient_data[patient_id] = patient.model_dump(exclude=['patient_id'])
    save_data(patient_data)
    return JSONResponse(status_code=201, content={'message': f"Patient created successfully with details: {patient_data[patient_id]}"})

@hello_app.put("/edit/{patient_id}")
def update_patient_id(patient_id: str, patient_update: PatientUpdate):
    if patient_id not in patient_data: 
        raise HTTPException(status_code=404, detail='Patient ID not found')
    else:
        existing_patient_details = patient_data[patient_id]
        updated_patient_data = patient_update.model_dump(exclude_unset=True)
        for key, value in updated_patient_data.items():
            existing_patient_details[key] = value
        existing_patient_details['patient_id'] = patient_id
        existing_patient_details_pydantic = Patient(**existing_patient_details)
        patient_data[patient_id] = existing_patient_details_pydantic.model_dump(exclude='patient_id')
    # Write new info
    save_data(patient_data)
    return JSONResponse(status_code=201, 
                        content={'message': f"Patient updated successfully with details: {patient_data[patient_id]}"})