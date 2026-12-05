# First app for fast api
from fastapi import FastAPI

hello_app = FastAPI()

@hello_app.get("/")
def hello():
    return {"message": "Hello, World!"}

@hello_app.get("/about")
def about():
    return {"custom_message": "This is my first FAST API test app"}
