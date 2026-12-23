from fastapi import FastAPI,Path,HTTPException,Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, computed_field
from typing import Annotated, Literal, Optional
import json

app = FastAPI()

class Patient(BaseModel):
    
    id:      Annotated[str, Field(..., description='ID of the patient', examples=['P001'])]
    name :   Annotated[str,Field(...,desription = "Name of the patient")]
    city :   Annotated[str,Field(...,desription = "City of the patient")]
    age  :   Annotated[int,Field(..., gt=0, lt=100,description = "Age of the patient")]
    gender : Annotated[Literal['male','female','others'],Field(...,description = "Gender of the patient")]
    height : Annotated[float, Field(..., gt=0,description = "height of the patient in mtr")]
    weight : Annotated[float,Field(..., gt=0, decrition = "weight of the patient in kg")]

    @computed_field
    @property
    def bmi(self) -> float:
        bmi = round(self.weight / (self.height**2),2)
        return bmi

    @computed_field
    @property 
    def verdict(self) -> str:

        if self.bmi < 18.5:
            return 'Underweight'
        elif self.bmi < 25:
            return 'normal'
        elif self.bmi < 30:
            return 'Normal'
        else :
            return 'Obese'

####################################################
class PatientUpdate(BaseModel):

    name:   Annotated[Optional[str], Field(default=None)]
    city:   Annotated[Optional[str], Field(default=None)]
    age:    Annotated[Optional[int], Field(default=None, gt=0)]
    gender: Annotated[Optional[Literal['male', 'female']], Field(default=None)]
    height: Annotated[Optional[float], Field(default=None, gt=0)]
    weight: Annotated[Optional[float], Field(default=None, gt=0)]

#####################################################

def load_data():
    with open('patients.json','r') as f:
        data = json.load(f)
    return data

####################################################

def save_data(data):
    with open('patients.json','w') as f:
        json.dump(data,f)

####################################################

@app.get("/")
def hello():
    return {"message":"Hello Yash"}

######################################################

@app.get("/users")
def get_users():
    return {"users": ["Yash", "Rahul", "Amit"]}

######################################################

@app.get('/view')
def view():
    data = load_data()
    return data
#######################################################

@app.get('/patient/{patient_id}')
def patient_info(patient_id : str = Path(...,description = "Id of the Patient",example = "P001")):
    data = load_data()

    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code = 400 , detail = "Data Not Found")

########################################################

@app.get('/sort')
def sort_data(sort_by : str = Query(...,description = "Sort on the basis of height weight and bmi"), 
              order : str = Query('asc', description = "asc or desc")):

    valid_feilds = ['height','weight','bmi']

    if sort_by not in valid_feilds:
        raise HTTPException(status_code = 400, detail = f'Incorrect feild {valid_feilds}')

    if order not in ['asc','desc'] :
        raise HTTPException(status_code = 400, detail = f"Incorrect order {order}")

    data = load_data()

    sort_order = True if order =='desc' else False

    sorted_data = sorted(data.values() , key=lambda x : x.get(sort_by,0), reverse = sort_order)

    return sorted_data

#######################################################

@app.post('/create')
def create_patient(patient : Patient):
    # load data
    data = load_data()

    # check pt is already exists or not
    if patient.id in data:
        raise HTTPException(status_code = 400, detail = 'Patient already exists')

    #add new pt to database
    data[patient.id] = patient.model_dump(exclude={'id'})

    #save into thejson file
    save_data(data)

    return JSONResponse(status_code = 201, content = {'message' : "Patient created successfully"})


@app.put('/edit/{patient_id}')
def update_patient(patient_id:str, patient_update: PatientUpdate):
    #load data
    data = load_data()

    #check pt id in data
    if patient_id not in data:
        raise HTTPException(status_code = 404, detail = "Patient Not Found")

    # select data related given id frm original data
    existing_patient_info = data[patient_id]

    #convert the pydantic object into the dict and exculde the non value variables
    updated_patient_info = patient_update.model_dump(exclude_unset=True)

    for key, value in  updated_patient_info.items():
        existing_patient_info[key] = value

    # existing pt info to pydantic object for bmi and verdict calculate
    existing_patient_info['id'] = patient_id
    patient_pydantic_object = Patient(**existing_patient_info)

    existing_patient_info = patient_pydantic_object.model_dump(exclude='id')

    #add this data to dict
    data[patient_id]  = existing_patient_info

    save_data(data)

    return JSONResponse(status_code = 200 , content = {'message' : 'Patient updated'})


@app.delete('/delete/{patient_id}')
def del_patient(patient_id : str):

    data = load_data()

    if patient_id not in data:
        raise HTTPException(status_code = 404 , detail = "Patient Not Found")

    del data[patient_id]

    save_data(data)

    return JSONResponse(status_code = 200, content = {'message' : 'patient info deleted'})


 
