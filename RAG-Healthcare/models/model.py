from sqlalchemy import Column, Integer, String , DateTime ,Boolean
from datetime import datetime
from database.db import base


class chatsaverclass(base):
    __tablename__ = "chatsavermodel"
    id = Column(Integer, primary_key=True, autoincrement=True)
    question = Column(String)
    response = Column(String)
    

class patient_visit(base):
    __tablename__ = "patient_visit"
    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_name = Column(String)
    intime = Column(DateTime, default=datetime.utcnow)
    outtime = Column(DateTime, nullable=True)

class Patient_details(base):
    __tablename__ = "Patient_details"
    id = Column(Integer, primary_key=True, autoincrement=True)
    patient_name = Column(String)
    prescription = Column(String)
    insurance = Column(Boolean, default=False)



