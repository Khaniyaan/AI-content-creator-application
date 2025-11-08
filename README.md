# 🧠 AI Content Generator (Merged Full App)

This is a full working version of the AI Content Generator.
It includes:
- FastAPI backend (AI + Database)
- Frontend (HTML page served by FastAPI)
- SQLite database to remember your prompts and AI outputs.

## 🚀 How to Run in PyCharm

1. **Open the folder** `ai_content_gen_merged` in PyCharm.
2. **Create a virtual environment** when PyCharm asks (or manually in Settings → Interpreter).
3. **Open the Terminal** (bottom of PyCharm) and run:
   ```bash
   pip install -r requirements.txt
   ```
4. (Optional) Set your OpenAI key if you want real AI output:
   ```bash
   # Windows (PowerShell)
   $env:OPENAI_API_KEY="your_api_key_here"
   # macOS/Linux
   export OPENAI_API_KEY="your_api_key_here"
   ```
   If no key is set, you'll get a MOCK reply (for testing).

5. **Run the app** by clicking the green ▶ "Run main" button in PyCharm or run:
   ```bash
   uvicorn main:app --reload
   ```
6. **Open your browser** and visit:
   👉 http://127.0.0.1:8000

7. **Type a prompt**, choose tone/style, click "Generate".

Your AI-generated text will appear, and it will be saved in a local database (`history.db`).  
Scroll down to see all your previous prompts and answers.

Enjoy coding like a pro! 💙
