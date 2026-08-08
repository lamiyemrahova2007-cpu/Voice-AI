import os
import shutil
import sqlite3
from fastapi import FastAPI, UploadFile, File
from groq import Groq
from google import genai

app = FastAPI(title="Voice AI Backend")

# API açarları
GROQ_API_KEY = ""
GEMINI_API_KEY = ""

# Müştəriləri başladırıq
groq_client = Groq(api_key=GROQ_API_KEY)
genai_client = genai.Client(api_key=GEMINI_API_KEY)

UPLOAD_DIR = "uploaded_audio"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# SQLite Verilənlər Bazasını yaradırıq
DB_NAME = "voice_ai.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT,
            transcript TEXT,
            summary TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

@app.get("/")
def read_root():
    return {"status": "ok", "message": "Voice AI serveri uğurla çalışır!"}

@app.post("/upload-audio/")
async def upload_audio(file: UploadFile = File(...)):
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    
    # 1. Faylı qovluğa yaddaşa yazırıq
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    try:
        # 2. Səsi mətnə çeviririk (Groq Whisper)
        with open(file_path, "rb") as audio_file:
            transcription = groq_client.audio.transcriptions.create(
                file=(file.filename, audio_file.read()),
                model="whisper-large-v3",
            )
        transcript_text = transcription.text

        # 3. Mətni Gemini ilə xülasə edib vacib punktları ayırırıq
        response = genai_client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"Bu mətni oxuyub əsas xülasəsini, vacib punktları və tapşırıqları qısa və səliqəli şəkildə yaz:\n\n{transcript_text}"
        )
        summary_text = response.text

        # 4. Nəticəni SQLite bazasında saxlayırıq
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO notes (filename, transcript, summary) VALUES (?, ?, ?)", 
                       (file.filename, transcript_text, summary_text))
        conn.commit()
        conn.close()

        return {
            "status": "success",
            "filename": file.filename,
            "transcript": transcript_text,
            "summary": summary_text
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}