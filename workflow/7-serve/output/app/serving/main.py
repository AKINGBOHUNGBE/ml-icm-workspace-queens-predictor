"""The Assignment 2 app, extended with /predict.

Run from this app folder:
    uvicorn serving.main:app --port 8000
"""

from datetime import date

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from serving.model import Predictor, ServingError

app = FastAPI(title="Queens above-median predictor")
predictor = Predictor()


# --- From Assignment 2 ---------------------------------------------------------

@app.get("/")
def read_root():
    return {"Hello": "World"}


@app.get("/add/{a}/{b}")
def add(a: int, b: int):
    """Takes two integers and returns their sum."""
    return {"sum": int(a) + int(b)}


# --- Assignment 5 --------------------------------------------------------------

class PredictRequest(BaseModel):
    address: str = Field(min_length=1, max_length=200,
                         examples=["19-24 81 STREET, QUEENS, NY 11370"])
    sale_date: date = Field(examples=["2025-06-15"])


@app.exception_handler(ServingError)
def serving_error(request: Request, error: ServingError):
    return JSONResponse(status_code=error.status, content=error.body)


@app.post("/predict")
def predict(request: PredictRequest):
    """Chance that a Queens home sells above its ZIP's median of the last 12 months of sales."""
    return predictor.predict(request.address, request.sale_date)
