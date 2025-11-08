from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import openai, os, io
from fastapi.responses import RedirectResponse
from starlette.responses import FileResponse
from starlette.status import HTTP_303_SEE_OTHER
from database import SessionLocal, History
from fastapi.responses import StreamingResponse

app = FastAPI(title="AI Content Generator")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

openai.api_key = os.getenv("OPENAI_API_KEY", None)


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    db = SessionLocal()
    history = db.query(History).all()
    db.close()
    return templates.TemplateResponse("index.html", {"request": request, "history": history, "output": None})


@app.post("/", response_class=HTMLResponse)
async def generate(
        request: Request,
        prompt: str = Form(...),
        tone: str = Form("neutral"),
        style: str = Form("blog"),
        category: str = Form("blog"),
        length: int = Form(120)
):
    # 🧩 Step 1 — define defaults
    text = ""
    word_count = 0

    # 🧩 Step 2 — if no prompt entered
    if not prompt.strip():
        return templates.TemplateResponse("index.html", {
            "request": request,
            "output": "Please enter a prompt!",
            "history": [],
            "word_count": word_count
        })

    # 🧩 Step 3 — check API key and generate mock or real response
    if not openai.api_key:
        text = f"[MOCK OUTPUT] ({tone}, {style}, {length}) - AI generated for: {prompt}"
    else:
        try:
            resp = openai.ChatCompletion.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a helpful content creator."},
                    {"role": "user", "content": f"Category: {category}\nTone: {tone}\nStyle: {style}\nPrompt: {prompt}"}
                ],
                max_tokens=length,
                temperature=0.8
            )
            text = resp.choices[0].message.content
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    # 🧩 Step 4 — calculate word count (only if text exists)
    if text:
        word_count = len(text.split())

    # 🧩 Step 5 — Save to DB
    db = SessionLocal()
    record = History(prompt=prompt, response=text)
    db.add(record)
    db.commit()
    history = db.query(History).all()
    db.close()

    # 🧩 Step 6 — Return response with word count
    return templates.TemplateResponse("index.html", {
        "request": request,
        "output": text,
        "history": history,
        "word_count": word_count
    })


@app.post("/summarize")
async def summarize(request: Request, text: str = Form(...)):
    if not openai.api_key:
        summary = "[MOCK SUMMARY] " + text[:100] + "..."
    else:
        resp = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a summarizer bot."},
                {"role": "user", "content": f"Summarize this text: {text}"}
            ],
            max_tokens=120
        )
        summary = resp.choices[0].message.content
    return templates.TemplateResponse("index.html", {"request": request, "output": summary, "history": []})


@app.post("/clear")
def clear_history(request: Request):
    db = SessionLocal()
    db.query(History).delete()
    db.commit()
    db.close()
    # redirect back to the homepage instead of returning JSON
    return RedirectResponse(url="/", status_code=HTTP_303_SEE_OTHER)


@app.get("/download")
def download_history():
    db = SessionLocal()
    data = db.query(History).all()
    db.close()

    # Check if history is empty
    if not data:
        content = "No history found!"
    else:
        content = "\n\n".join([f"Prompt: {d.prompt}\nResponse: {d.response}" for d in data])

    # Write content to memory (not disk)
    file_like = io.BytesIO(content.encode('utf-8'))

    return StreamingResponse(file_like, media_type="text/plain",
                             headers={"Content-Disposition": "attachment; filename=history.txt"})


from fastapi import Body


@app.post("/fix_grammar")
async def fix_grammar(data: dict = Body(...)):
    text = data.get("text", "")
    if not text.strip():
        return "No text to fix!"

    # If no OpenAI key is set, return a mock output
    if not openai.api_key:
        return "🧠 [Mock Output] Grammar corrected successfully!"

    try:
        response = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are an expert English editor who fixes grammar and clarity."},
                {"role": "user",
                 "content": f"Please correct the grammar, spelling, and punctuation of this text:\n\n{text}"}
            ],
            max_tokens=500,
            temperature=0.4
        )
        corrected = response.choices[0].message.content
        return corrected
    except Exception as e:
        return f"Error: {str(e)}"
