# First app for fast api
from fastapi import FastAPI, Path, HTTPException, Query
import json
from copy import deepcopy

hello_app = FastAPI(description="A sample API")

with open("./data/patient_info.json", "rb") as file:
    patient_data = json.load(file)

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