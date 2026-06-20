import os
import sys
from datetime import datetime
from pathlib import Path
import requests
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")

if not API_KEY:
    print("=" * 60)
    print("[ERROR] No DEEPSEEK_API_KEY env var found")
    print("=" * 60)
    print("Run this first in PowerShell:")
    print('  $env:DEEPSEEK_API_KEY="sk-your-key"')
    print("=" * 60)
    sys.exit(1)

print(f"[OK] API key loaded, length={len(API_KEY)}")

PROMPT = """You are a senior HR expert with 10 years experience.

Score this resume on 10 dimensions (each 0-10):

1. Content completeness
2. Layout clarity
3. Keyword match (vs target job)
4. Quantified data
5. Action verbs
6. Experience relevance
7. Skills balance
8. Length control
9. Typos / format
10. Differentiation

Output format (strict):

## Total Score
X.X / 10
Rating: [Excellent 8.5+ / Good 7-8.5 / Needs Work < 7]

## 10 Dimensions
| Dimension | Score | 1-line Comment |
|---|---|---|
| Content completeness | X/10 | xxx |
| Layout clarity | X/10 | xxx |
| Keyword match | X/10 | xxx |
| Quantified data | X/10 | xxx |
| Action verbs | X/10 | xxx |
| Experience relevance | X/10 | xxx |
| Skills balance | X/10 | xxx |
| Length control | X/10 | xxx |
| Typos / format | X/10 | xxx |
| Differentiation | X/10 | xxx |

## Top 3 Improvements
1. [Most Critical] xxx - how to fix
2. [Second] xxx - how to fix
3. [Bonus] xxx - how to fix

## 3 Rewrite Examples
Example 1: [Most Critical]
Before: xxx
After: xxx

Example 2: [Second]
Before: xxx
After: xxx

Example 3: [Bonus]
Before: xxx
After: xxx

[Resume]
{resume}

[Target Role]
{role}
"""

app = FastAPI()

# Load HTML
HTML_PATH = os.path.join(os.path.dirname(__file__), "index.html")
with open(HTML_PATH, "r", encoding="utf-8") as f:
    HTML = f.read()

@app.get("/", response_class=HTMLResponse)
async def home():
    return HTML

@app.post("/grade")
async def grade(req: dict):
    try:
        role = req.get("role", "").strip()
        resume = req.get("resume", "").strip()
        if not role or not resume:
            return {"error": "Role and resume are both required"}

        prompt = PROMPT.replace("{resume}", resume).replace("{role}", role)
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Grading: role={role}, resume_len={len(resume)}")

        r = requests.post(
            "https://api.deepseek.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
            json={
                "model": "deepseek-chat",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.7,
                "max_tokens": 4000
            },
            timeout=60
        )

        if r.status_code != 200:
            return {"error": f"DeepSeek API error {r.status_code}: {r.text[:300]}"}

        report = r.json()["choices"][0]["message"]["content"]

        full = "[AI Resume Optimization Report] 9.9 Trial Version\n\n"
        full += "Target Role: " + role + "\n"
        full += "Date: " + datetime.now().strftime("%Y-%m-%d") + "\n\n"
        full += report + "\n\n"
        full += "---\n\n"
        full += "Feedback:\n"
        full += "- 79 yuan Deep Optimization (1v1 + 3 revisions)\n"
        full += "- 199 yuan Full Package (resume + mock interview + cover letter)\n"
        full += "- 24h full refund if not satisfied\n"
        full += "Thanks! Wish you offers!"

        # Save
        Path("reports").mkdir(exist_ok=True)
        fname = "reports/" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".md"
        Path(fname).write_text(full, encoding="utf-8")
        print(f"  Saved: {fname}")

        return {"report": full}

    except Exception as e:
        print(f"Error: {e}")
        return {"error": f"Internal error: {e}"}

if __name__ == "__main__":
    import uvicorn
    print("=" * 60)
    print("AI Resume Grader v1.5 starting...")
    print("=" * 60)
    print(f"  Open browser: http://localhost:8000")
    print(f"  Stop: Ctrl + C")
    print("=" * 60)
    uvicorn.run(app, host="127.0.0.1", port=8000)
