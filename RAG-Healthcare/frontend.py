from datetime import datetime, date, time
import streamlit as st
import requests
BASE_URL = "http://127.0.0.1:8000"
import streamlit as st
import requests

st.title("Healthcare Clinical Assistant")
BASE_URL = "http://127.0.0.1:8000"

with st.form("patient_form"):
    name = st.text_input("Enter patient name")
    pres = st.text_input("Enter prescription")
    insc = st.selectbox("Insurance status", ["True", "False"])
    submit = st.form_submit_button("Submit")
    if submit:
        if name and pres:
            res = requests.post(
                f"{BASE_URL}/patients_details",
                json={
                    "patient_name": name,
                    "prescription": pres,
                    "insurance": insc})
            if res.status_code == 200:
                data = res.json()
                st.success(data["message"])
            else:
                st.error(res.text)
        else:
            st.warning(" enter the details")
with st.form("patient_visiting_form"):
    name = st.text_input("Enter patient name")
    visit_date = st.date_input("Visit date")
    visit_time = st.time_input("Visit time")
    intime = datetime.combine(visit_date, visit_time)
    still_admitted = st.checkbox("Patient still admitted")
    outtime = None
    if not still_admitted:
        out_date = st.date_input("Exit date")
        out_time = st.time_input("Exit time")
        outtime = datetime.combine(out_date, out_time)
    submit = st.form_submit_button("Submit")
    if submit:
        if name:
            res = requests.post(
                f"{BASE_URL}/visiting_update",
                json={
                    "patient_name": name,
                    "intime": intime.isoformat(),
                    "outtime": outtime.isoformat() if outtime else None
                }
            )
            if res.status_code == 200:
                data = res.json()
                st.success(data["message"])
            else:
                st.error(res.text)
        else:
            st.warning("Please enter patient name")
with st.form("ai-form"):
    name = st.text_input("Please enter the patient name")
    query = st.text_input("Please enter the query")
    submit = st.form_submit_button("Submit")
    if submit:
        if name and query:
            res = requests.post(
                f"{BASE_URL}/main_process",
                json={
                    "a": name,
                    "b": query
                }
            )
            if res.status_code == 200:
                data = res.json()
                st.write(data["result"])  
            else:
                st.error(res.text)
        else:
            st.warning("Please enter patient name and query")
















