from sqlalchemy.orm import Session
from groq import Groq
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from pathlib import Path
from pypdf import PdfReader
import os
import shutil
from fastapi import UploadFile, File
from models.model import patient_visit ,Patient_details

embed_model = SentenceTransformer("all-MiniLM-L6-v2")
client = Groq(api_key="") 

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAVE_DIR = os.path.join(BASE_DIR, "docs")
os.makedirs(SAVE_DIR, exist_ok=True)


def pdfsaver(file: UploadFile = File(...)):
    if file.content_type != "application/pdf":
        return {"error": "Only PDF files are allowed"}
    save_path = os.path.join(SAVE_DIR, file.filename)
    with open(save_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    return {"message": "PDF uploaded successfully , "}

def load_chunks(text,source,chunk_size=200):
    chunks = []
    start = 0
    while start < len(text) :
        end = start + chunk_size
        chunk_text = text[start:end]
        chunks.append({
            "text": chunk_text,
            "source": source,
        })
        start = end
    return chunks

def load_file(file):
    reader = PdfReader(file)
    text = ""
    for page in reader.pages:
        text = text + page.extract_text()
    return text

def load_folders(folder_path):
    all_chunks = []
    folders = os.listdir(folder_path)
    for file in folders:
        file_path = os.path.join(folder_path,file) 
        text  = load_file(file_path)
        chunks = load_chunks(text,file)
        all_chunks.extend(chunks)
    return all_chunks
        
def embedding(chunk):
    embedded_value = embed_model.encode(chunk)
    if len(embedded_value.shape)==1:
        embedded_value = embedded_value.reshape(1,-1)
    return embedded_value

def create_index(embedded_data):
    dim = embedded_data.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(np.array(embedded_data))
    return index

def search(chunks,query,index,top_k=2):
    query_embed = embed_model.encode(query)
    if len(query_embed.shape)==1:
        query_embed = query_embed.reshape(1,-1)
    distance, indices = index.search(np.array(query_embed),top_k)
    result = []
    for i in indices[0]:
        result.append(chunks[i])
    return result

def response(patient_text, query, context):

    context_data = ""

    for data in context:
        if isinstance(data, dict):
            context_data += data.get("text", "") + "\n\n"
        else:
            context_data += str(data) + "\n\n"

    context_data += "Patient Information:\n" + patient_text + "\n\n"

    prompt = f"""
Answer only from the following context.
Context:
{context_data}
Query:
{query}
"""

    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
    )

    return completion.choices[0].message.content

def visiting_service(name, intime, outtime, db: Session):
    new_visit = patient_visit(
        patient_name=name,
        intime=intime,
        outtime=outtime)
    db.add(new_visit)
    db.commit()
    db.refresh(new_visit)
    return {"message": "Patient visit saved successfully"}

def Patients_details_service(name , prescription , insurance , db :Session):
    
    existing_patient = db.query(Patient_details).filter(Patient_details.patient_name == name).first()
    if existing_patient:
        return {"message": "Patient name already exists - Failed to update patient details"}
    details = Patient_details(patient_name = name ,prescription = prescription , insurance = insurance )
    db.add(details)
    db.commit()
    db.refresh(details)
    return {"message": "Patient details saved successfully"}

def ragcall(query : str):
    chunks = load_folders("docs")
    embed = embedding(chunks)
    index = create_index(embed)
    search_data = search(chunks,query,index)
    output = response(query,search_data)
    return ({"result" : output})

def patient_rag_call(patient_text, query ):
    chunks = load_folders("docs")
    all_chunks = chunks + [patient_text]
    embed = embedding(all_chunks)
    index = create_index(embed)
    search_data = search(all_chunks, query, index)
    output = response(patient_text, query, search_data)
    return ({"result" : output})

def raq_patient_details(name , query , db :Session):
    correct_name = db.query(Patient_details).filter(Patient_details.patient_name == name).first()
    if correct_name:
        patient_details = db.query(Patient_details).filter(Patient_details.patient_name == name).all()
        visiting_details = db.query(patient_visit).filter(patient_visit.patient_name == name).all()
        patient_entire_details = patient_details + visiting_details
        text_lines = []
        for d in patient_entire_details:
            if hasattr(d, "prescription"):
                text_lines.append(
                    f"Patient Name: {d.patient_name}, Prescription: {d.prescription}, Insurance: {d.insurance}")
            else:
                text_lines.append(f"Visit -> In Time: {d.intime}, Out Time: {d.outtime}")
        patient_text = "\n".join(text_lines)
        return patient_rag_call(patient_text , query )
    else :
        return {"message" : "The selected patient doesn't exist"}
    








