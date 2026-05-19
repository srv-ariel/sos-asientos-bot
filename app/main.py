from fastapi import FastAPI, Request, UploadFile, File, BackgroundTasks
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import os
import shutil
from logic.processor import read_excel_file, validate_asientos, load_cuentas_contables
from logic.bot_manager import bot_manager

app = FastAPI()

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
PROJECT_DIR = os.path.dirname(BASE_DIR)
# Directory for initial files if they haven't been uploaded yet
CUENTAS_FILE = os.path.join(PROJECT_DIR, "otros_files", "30-12345678-1_cuentas_contables.xls")
TEMPLATE_FILE = os.path.join(PROJECT_DIR, "otros_files", "template-sos-asientos.xlsx")

# Global state for current data
current_consolidado = []

@app.on_event("startup")
async def startup_event():
    if not os.path.exists(UPLOAD_DIR):
        os.makedirs(UPLOAD_DIR)

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")

@app.get("/template")
async def download_template():
    if os.path.exists(TEMPLATE_FILE):
        return FileResponse(TEMPLATE_FILE, filename="template-sos-asientos.xlsx")
    return JSONResponse({"error": "Template not found"}, status_code=404)

@app.post("/upload")
async def upload_files(
    file: UploadFile = File(...),
    cuentas_file: UploadFile = File(...)
):
    global current_consolidado
    
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    cuentas_path = os.path.join(UPLOAD_DIR, cuentas_file.filename)
    with open(cuentas_path, "wb") as buffer:
        shutil.copyfileobj(cuentas_file.file, buffer)
    
    try:
        # Load valid accounts from uploaded file
        cuentas_validas = load_cuentas_contables(cuentas_path)
        
        # Read and validate
        current_consolidado = read_excel_file(file_path)
        errors = validate_asientos(current_consolidado, cuentas_validas)
        
        if errors:
            return JSONResponse({"success": False, "errors": errors})
        
        return JSONResponse({"success": True, "count": len(current_consolidado)})
    except Exception as e:
        return JSONResponse({"success": False, "errors": [{"id": "Error", "desc": "Sistema", "messages": [str(e)]}]})

@app.post("/open-browser")
async def open_browser():
    try:
        bot_manager.start_browser()
        return {"success": True}
    except Exception as e:
        return {"success": False, "message": str(e)}

@app.post("/start-bot")
async def start_bot():
    global current_consolidado
    if not current_consolidado:
        return {"success": False, "message": "No hay datos cargados"}
    
    if bot_manager.web is None:
        return {"success": False, "message": "El navegador no está abierto"}
        
    bot_manager.run_import(current_consolidado)
    return {"success": True}

@app.get("/progress")
async def get_progress():
    return {
        "progress": bot_manager.progress,
        "total": bot_manager.total,
        "is_running": bot_manager.is_running,
        "logs": bot_manager.logs,
        "current_action": bot_manager.current_action
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)