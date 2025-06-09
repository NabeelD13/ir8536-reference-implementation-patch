from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict

app = FastAPI(title="Ecosystem-X Traceability API")

# In-memory store (temporary placeholder)
record_store: Dict[str, dict] = {}

class Record(BaseModel):
    id: str
    data: dict

@app.post("/records", status_code=201)
def create_record(record: Record):
    record_store[record.id] = record.data
    return {"status": "record received", "data": record.data}

@app.get("/records/{record_id}")
def get_record(record_id: str):
    if record_id not in record_store:
        raise HTTPException(status_code=404, detail="Record not found")
    return {"record_id": record_id, "data": record_store[record_id]}
