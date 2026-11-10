from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, Query
from rq_client import queue
from worker import process_query




app =  FastAPI()

@app.get("/")
def home():
    return {"status": "Server is up and running"}

@app.get("/chat")
def chat(query:str=Query(...,description = "user message")):
    job = queue.enqueue(process_query,query)
    return {"status": "queued", "job_id": job.id}

@app.get("/job-status")
def get_result(job_id: str = Query(..., description="Job ID")):
    job = queue.fetch_job(job_id)
    if job is None:
        return {"status": "not found", "result": None}
    return {"status": job.get_status(), "result": job.return_value}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)