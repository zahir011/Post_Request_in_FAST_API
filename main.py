# A Request body is used to send data to the server. 
# It is commonly used in POST, PUT, and PATCH requests. 
# In FastAPI, you can define a request body using Pydantic models.

# Step 1: client is sending data
# step 2: validating the data
# step 3: processing the data or adding the data to the database

from fastapi import FastAPI, Path, HTTPException, Query
from fastapi.responses import JSONResponse
import json
from typing import Annotated
from pydantic import BaseModel, Field, computed_field
from typing import Literal

app = FastAPI()

class Patient(BaseModel):

    id: Annotated[str, Field(..., description="Patient ID", example='P001')]
    name: Annotated[str, Field(..., description="Patient Name", example='John Doe')]
    city: Annotated[str, Field(..., description="City where the patient lives", example='New York')]
    age: Annotated[int, Field(..., gt=0, lt=120, description="Age of the patient", example=30)]
    gender: Annotated[Literal["Male", "Female", "Other"], Field(..., description="Gender of the patient", example="Male")]
    height: Annotated[float, Field(..., gt=0, description="Height in meters", example=3.5)]
    weight: Annotated[float, Field(..., gt=0, description="Weight in kg", example=70.0)]



    # computed field to calculate BMI:
    @computed_field
    @property
    def bmi(self) -> float:
        bmi = self.weight / (self.height ** 2)
        return round(bmi, 2)
    


    # computed field to give verdict based on BMI:
    @computed_field
    @property
    def verdict(self) -> str:

        if self.bmi < 18.5:
            return 'Underweight'
        elif 18.5 <= self.bmi < 25: 
            return 'Normal weight'
        elif 25 <= self.bmi < 30:
            return 'Overweight'
        else:
            return 'Obese'

    

def load_data():
    with open('patients.json', 'r') as f:
        data = json.load(f)
    return data

def save_data(data):
    with open('patients.json', 'w') as f:
        json.dump(data, f)



@app.get("/")
def home():
    return {"message": "Patient Management System API"}


@app.get("/about")
def about():
    return {'message':'A fully fucntional API to manage your patient records'}


@app.get('/view')
def view():
    data = load_data()

    return data


@app.get('/patient/{patient_id}')
def view_patient(patient_id: str = Path(..., description="The ID of the patient in the DB", example='P001')):
    # Load all the patient data
    data = load_data()

    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code=404, detail="Patient not found") 


@app.get('/sort')
def sort_patients(sort_by: str = Query(...,description='sort on the basis of height,weight or bmi'), order: str = Query('asc', description='sort order: asc or desc')):

    valid_fields = ['height','weight','bmi']

    if sort_by not in valid_fields:
        raise HTTPException(status_code=400, detail= f'Invalid fields select from {valid_fields}')
    
    if order not in ['asc', 'desc']:
        raise HTTPException(status_code=400, detail='Invalid order select from asc or desc')

    data = load_data()

    sort_order = True if order == 'desc' else False

    sorted_data = sorted(data.values(), key=lambda x: x.get(sort_by, 0), reverse=sort_order)

    return sorted_data


@app.post('/create')
def create_patient(patient: Patient):
    
    # Load existing data
    data = load_data()

    # check if the patient ID already exists
    if patient.id in data:
        raise HTTPException(status_code=400, detail='Patient with this ID already exists')

    # add the new patient to the database
    patient_data = patient.model_dump(exclude=['id']) # to convert the patient object to a dictionary
    data[patient.id] = patient_data

    # Save the updated data back to the json file
    with open('patients.json', 'w') as f:
        json.dump(data, f)

    return JSONResponse(content={"message": "Patient created successfully"}, status_code=201)
