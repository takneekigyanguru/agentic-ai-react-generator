import os
import json
import re
from google import genai

from dotenv import load_dotenv

load_dotenv()
# ---------- Configure Gemini API ----------
client = genai.Client(api_key=os.getenv("gemini_api_key"))

# ---------- Project root (where all files will go) ----------
# Change via .env: PROJECT_DIR=my-app
PROJECT_DIR = os.getenv("PROJECT_DIR", "generated_react_app")
os.makedirs(PROJECT_DIR, exist_ok=True)

# ---------- Helpers that place files under PROJECT_DIR ----------
def get_target_path(filename: str) -> str:
    """
    Resolve the final path to write to:
    - If filename is absolute -> keep it.
    - Otherwise place it under PROJECT_DIR, unless it's already prefixed with PROJECT_DIR.
    """
    if os.path.isabs(filename):
        return filename
    # remove leading './' or '.\' to normalize
    cleaned = filename.lstrip("./\\")
    # if user/model already included PROJECT_DIR at start, don't double prefix
    if cleaned == PROJECT_DIR or cleaned.startswith(PROJECT_DIR + os.sep):
        return os.path.abspath(cleaned)
    return os.path.abspath(os.path.join(PROJECT_DIR, cleaned))

def create_file(inp):
    filename = inp["filename"]
    content = inp["content"]
    target_path = get_target_path(filename)
    dir_path = os.path.dirname(target_path)
    if dir_path and not os.path.exists(dir_path):
        os.makedirs(dir_path, exist_ok=True)
    with open(target_path, "w", encoding="utf-8") as f:
        f.write(content)
    # return path relative to working dir so it's readable
    rel = os.path.relpath(target_path, start=os.getcwd())
    return f"File '{rel}' created."

def list_project_files(_=None):
    if not os.path.exists(PROJECT_DIR):
        return "(no files yet)"
    files = []
    for root, _, filenames in os.walk(PROJECT_DIR):
        for fname in filenames:
            abs_path = os.path.join(root, fname)
            rel_to_project = os.path.relpath(abs_path, start=PROJECT_DIR)
            files.append(rel_to_project)
    return "\n".join(sorted(files)) if files else "(no files yet)"

# ---------- Tools for agent ----------
TOOLS = {
    "create_file": lambda inp: create_file(inp),
    "list_files": lambda _: list_project_files(_),
    "echo": lambda text: text
}

# ---------- System prompt ----------
SYSTEM_PROMPT = """
You are an agent that creates ReactJS apps using these tools:
- create_file({filename, content}): write a file
- list_files(): list current files
- echo(text): print text

You MUST respond ONLY in **valid JSON** with these fields:
- action: string, one of ["create_file", "list_files", "echo", "DONE"]
- input: content for the action

Do NOT write anything outside JSON.

The app must include:
- package.json
- public/index.html
- src/App.js
- src/index.js
- src/index.css

Example:
{"action": "create_file", "input": {"filename": "src/App.js", "content": "import React from 'react'; ..."}}
"""

# ---------- Model call ----------
def run_model(prompt):
    response = client.models.generate_content(
        model="gemini-2.5-flash",  # or gemini-1.5-t for smaller/demo
        contents=f"{SYSTEM_PROMPT}\nUser: {prompt}"
    )
    text = response.text

    # Extract last JSON block
    matches = re.findall(r"\{.*\}", text, re.DOTALL)
    if matches:
        return matches[-1]
    else:
        print("⚠️ No JSON found in model output, returning empty JSON")
        return "{}"

# ---------- Agent runner ----------
def run_agent(goal):
    print(f"🎯 Goal: {goal}\n")
    # Hint the model that files should be created under PROJECT_DIR
    conversation = f"Goal: {goal}\nCreate all files under the folder '{PROJECT_DIR}'.\nStart planning the React app."

    for step in range(15):
        print(f"\n--- Step {step+1} ---")
        reply = run_model(conversation)
        print("🤖 Model reply:", reply)

        try:
            obj = json.loads(reply)
        except json.JSONDecodeError:
            print("❌ Could not parse JSON. Stopping.")
            break

        action = obj.get("action")
        inp = obj.get("input")

        if action == "DONE":
            print("✅ Final Summary:", inp)
            break
        elif action in TOOLS:
            output = TOOLS[action](inp)
            print(f"⚙️ {action} ->", output)
            conversation += f"\nTool result ({action}): {output}"
        else:
            print("❌ Unknown action. Stopping.")
            break

# ---------- Define goal ----------
goal = """
Create a fully working ReactJS ToDo app with the following structure:
- package.json
- public/index.html
- src/App.js with add/delete ToDo functionality
- src/index.js
- src/index.css

Generate each file step by step using create_file, respond ONLY in JSON as per SYSTEM_PROMPT.
Make sure the generated app can run with 'npm install' and 'npm start' without missing files.
"""

# ---------- Run agent ----------
run_agent(goal)
