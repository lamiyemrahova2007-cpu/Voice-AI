import os
import shutil
from fastapi import FastAPI, UploadFile, File
from groq import Groq

app = FastAPI(title="Voice AI Backend")

# WhatsApp-dan kopyaladığınız API açarını dırnaqların arasına yapışdırın
GROQ_API_KEY = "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" 
client = Groq(api_key=GROQ_API_KEY)

UPLOAD_DIR = "uploaded_audio"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.get("/")
def read_root():
    return {"status": "ok", "message": "Voice AI serveri uğurla çalışır!"}

@app.post("/upload-audio/")
async def upload_audio(file: UploadFile = File(...)):
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    
    # Faylı yaddaşa yazırıq
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Səs faylını Whisper AI vasitəsilə mətnə çeviririk
    try:
        with open(file_path, "rb") as audio_file:
            transcription = client.audio.transcriptions.create(
                file=(file.filename, audio_file.read()),
                model="whisper-large-v3",
            )
        return {
            "status": "success",
            "filename": file.filename,
            "text": transcription.text
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}