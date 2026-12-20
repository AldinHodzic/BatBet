from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates

app = FastAPI()
templates = Jinja2Templates(directory="templates")

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse(request, "home.html")

@app.get("/about")
async def about(request: Request):
    return templates.TemplateResponse(request, "about.html")

@app.get("/contact")
async def contact(request: Request):
    return templates.TemplateResponse(request, "contact.html")

@app.get("/login")
async def login(request: Request):
    return templates.TemplateResponse(request, "login.html")

@app.get("/register")
async def register(request: Request):
    return templates.TemplateResponse(request, "register.html")

@app.post("/login")
async def login(request: Request):
    form_data = await request.form()
    return {"form_data": form_data}

@app.post("/register")
async def register(request: Request):
    form_data = await request.form()
    return {"form_data": form_data}