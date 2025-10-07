from fastapi import FastAPI, Request, UploadFile, File, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from PyPDF2 import PdfReader
from docx import Document
import google.generativeai as genai
from dotenv import load_dotenv
import os

import uvicorn

load_dotenv()  # Load Gemini API key from .env
genai.configure(api_key=os.getenv("GENIE_API_KEY"))

app = FastAPI()

# Templates & static
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

# Homepage
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# About
@app.get("/about", response_class=HTMLResponse)
async def about(request: Request):
    return templates.TemplateResponse("about.html", {"request": request})

# Contact
@app.get("/contact", response_class=HTMLResponse)
async def contact(request: Request):
    return templates.TemplateResponse("contact.html", {"request": request})

# Chat page
@app.get("/chat", response_class=HTMLResponse)
async def chat(request: Request):
    return templates.TemplateResponse("chat.html", {"request": request, "history": []})

# Handle chat messages + file uploads
@app.post("/chat")
async def chat_post(
    request: Request,
    message: str = Form(...),
    file: UploadFile | None = None
):
    content = message

    # Handle file upload
    if file:
        if file.filename.endswith(".pdf"):
            pdf_reader = PdfReader(file.file)
            file_content = ""
            for page in pdf_reader.pages:
                file_content += page.extract_text() or ""
            content += "\n" + file_content
        elif file.filename.endswith(".docx"):
            doc = Document(file.file)
            file_content = "\n".join([para.text for para in doc.paragraphs])
            content += "\n" + file_content
        elif file.filename.endswith(".txt"):
            file_content = (await file.read()).decode("utf-8")
            content += "\n" + file_content
        else:
            return JSONResponse({"error": "Unsupported file type"}, status_code=400)

    # Gemini 2.5 AI response
 # Replace this block:
# response = genai.chat.create(
#     model="gemini-2.5",
#     messages=[{"author": "user", "content": content}],
# )
# ai_text = response.last or "Sorry, I couldn't generate a response."

    # With this:
    try:
        response = genai.responses.create(
            model="gemini-2.5",
            input=content
        )
        ai_text = response.output_text or "Sorry, I couldn't generate a response."
    except Exception as e:
        ai_text = f"Error: {str(e)}"

    # Return both user message and AI response
    return JSONResponse({"user": message, "ai": ai_text})
uvicorn.run(app, host="127.0.0.1", port=8000)