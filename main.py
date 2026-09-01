import os
import uuid
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import FileResponse, HTMLResponse

app = FastAPI()

# Папка для хранения файлов
UPLOAD_DIR = "files"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Главная страница с формой загрузки
@app.get("/", response_class=HTMLResponse)
async def index():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Загрузка файла</title>
        <meta charset="utf-8">
    </head>
    <body>
        <h2>Загрузить файл</h2>
        <form action="/upload" method="post" enctype="multipart/form-data">
            <input type="file" name="file" required>
            <button type="submit">Загрузить</button>
        </form>
    </body>
    </html>
    """

# Обработка загрузки файла
@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    # Генерируем уникальное имя, чтобы не было конфликтов
    file_id = uuid.uuid4().hex[:8]
    ext = os.path.splitext(file.filename)[1] if file.filename else ""
    stored_name = f"{file_id}{ext}"
    file_path = os.path.join(UPLOAD_DIR, stored_name)

    # Сохраняем файл на диск
    content = await file.read()
    with open(file_path, "wb") as f:
        f.write(content)

    # Формируем прямую ссылку
    # ВАЖНО: Render выдаст вам свой URL, но код универсален – он берёт текущий host
    # Поэтому возвращаем относительный путь, а клиент сам подставит домен
    url = f"/files/{stored_name}"

    return {
        "success": True,
        "message": "Файл загружен",
        "original_filename": file.filename,
        "url": url,
        "direct_link_hint": f"https://ваш-домен.onrender.com{url}"
    }

# Отдача файла по прямой ссылке
@app.get("/files/{stored_name}")
async def get_file(stored_name: str):
    file_path = os.path.join(UPLOAD_DIR, stored_name)
    if not os.path.exists(file_path):
        return {"error": "Файл не найден"}
    return FileResponse(file_path, filename=stored_name)