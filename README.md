# ReactJS App Generator using Google Gemini AI

This project is a Python-based agent that uses **Google Gemini AI** to automatically generate a fully functional ReactJS application. The agent follows a structured workflow to create each file step by step, ensuring the app can run with `npm install` and `npm start`.

## Features

- Automatically generates ReactJS app files:
  - `package.json`
  - `public/index.html`
  - `src/App.js` with add/delete ToDo functionality
  - `src/index.js`
  - `src/index.css`
- Uses Google Gemini AI for planning and content generation.
- Agent responds in **JSON format** and executes actions like creating files and listing files.
- Step-by-step execution ensures all dependencies and file structures are correctly created.

## Requirements

- Python 3.10+
- Access to **Google Gemini API** with an API key.
- Required Python packages (listed in `requirements.txt`)

## Installation

1. Clone the repository:

```bash
git clone <repo-url>
cd <repo-directory>
