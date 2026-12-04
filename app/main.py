from pathlib import Path

from fastapi import FastAPI, UploadFile, File, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import StreamingResponse

from app.services.file_service import read_file
from app.services.validation_service import validate_data
from app.services.export_service import export_report
from app.database.db import init_db, save_check, get_history


app = FastAPI(
    title="Data Quality Checker",
    description="Система проверки корректности данных",
    version="1.0.0"
)

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR.parent / "uploads"

MAX_FILE_SIZE = 10 * 1024 * 1024

UPLOAD_DIR.mkdir(exist_ok=True)

init_db()

app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "static"),
    name="static"
)

templates = Jinja2Templates(directory=BASE_DIR / "templates")


@app.get("/")
def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )


@app.post("/upload")
async def upload_file(request: Request, file: UploadFile = File(...)):
    filename = file.filename or "file"
    extension = Path(filename).suffix.lower()

    if extension not in [".csv", ".xlsx", ".xls"]:
        return templates.TemplateResponse(
            request=request,
            name="index.html",
            context={
                "error": "Поддерживаются только CSV и Excel-файлы."
            },
            status_code=400
        )

    file_path = UPLOAD_DIR / Path(filename).name

    try:
        content = await file.read(MAX_FILE_SIZE + 1)

        if not content:
            raise ValueError("Загружен пустой файл")

        if len(content) > MAX_FILE_SIZE:
            return templates.TemplateResponse(
                request=request,
                name="index.html",
                context={
                    "error": "Размер файла превышает допустимые 10 МБ."
                },
                status_code=400
            )

        file_path.write_bytes(content)

        df = read_file(str(file_path))

        report = validate_data(df)

        save_check(filename, report)

        return templates.TemplateResponse(
            request=request,
            name="result.html",
            context={
                "filename": filename,
                "report": report,
                "export_available": True
            }
        )

    except Exception:
        return templates.TemplateResponse(
            request=request,
            name="index.html",
            context={
                "error": "Не удалось обработать файл. Проверьте его формат и содержимое."
            },
            status_code=400
        )

    finally:
        if file_path.exists():
            file_path.unlink()

        await file.close()


@app.get("/history")
def history(request: Request):
    records = get_history()

    return templates.TemplateResponse(
        request=request,
        name="history.html",
        context={
            "records": records
        }
    )


@app.post("/export")
async def export_results(request: Request):
    report = await request.json()

    output = export_report(report)

    return StreamingResponse(
        output,
        media_type="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=quality_report.csv"
        }
    )


@app.get("/health")
def health_check():
    return {"status": "ok"}

