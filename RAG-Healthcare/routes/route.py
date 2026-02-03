from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from models.schema import two_input,single_prompt ,Patients, Patients_visiting
from services.servic import raq_patient_details, Patients_details_service,ragcall , pdfsaver  , visiting_service
from database.deps import get_db
from fastapi import UploadFile, File


router33 = APIRouter()


@router33.post("/rag_pdf")
def upload_pdf(file: UploadFile = File(...)):
    return pdfsaver(file)

@router33.post("/rag_call")
def start(data: single_prompt):
    return ragcall(data.prompt)

@router33.post("/visiting_update")
def starting(data: Patients_visiting ,  db: Session = Depends(get_db)):
    return visiting_service(data.patient_name , data.intime , data.outtime , db) 

@router33.post("/patients_details")
def start_details(data: Patients,  db: Session = Depends(get_db)):
    return Patients_details_service(data.patient_name , data.prescription , data.insurance , db) 

@router33.post("/main_process")
def starting(data: two_input,  db: Session = Depends(get_db)):
    return raq_patient_details(data.a, data.b , db) 





# @router33.get("/oneuse")
# def start():
#     return {"message" : "hello , working"}

# @router33.get("/readdata")
# def start():
#     x=  readdata()
#     return {"answer" : x}

# http://127.0.0.1:8000/
# @router33.post("/enter_the_prompt")
# def start(data: single_prompt, db: Session = Depends(get_db)):
#     return groq_service(db,data.promp)
