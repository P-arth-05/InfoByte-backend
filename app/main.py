#this is the netry point of our application 
"""It is the central nervous system of your FastAPI application. 
It creates the actual server, configures its security settings, and plugs in all the routes 
defined in other files."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router #imports the router instance from the router.py file
from app.core.config import (
    APP_NAME,
    APP_VERSION
)
app = FastAPI( #this create the instance of the FastAPI server and assigns the paramenters defined here to the variable app

    title=APP_NAME,
    version=APP_VERSION,
    description="A web scraping based knowledge explorer"

)
app.add_middleware( #a middleware is essentially a function that runs before every request and after every response . it enables the frontend and the backend requests to efficiently communicate with each other

    CORSMiddleware,
    allow_origins=["*"], #this enables requests from any URL
    allow_credentials=True, #it allows the client to send cookies and HTTP authentication headers alons with the request and response bodies
    allow_methods=["*"], #it allows the client to send any HTTP method like GET, POST, PUT, DELETE etc
    allow_headers=["*"] #allows the client to send all HTTP headers

)
app.include_router(router) #this includes the router instance from the router.py file .
"""essentially all the api endpoints defined in the router.py file will be included in the fastapi 
server instance defined in this main.py file and the server will be able to listen to the requests 
and send the responses accordingly"""



