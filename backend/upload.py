
from fastapi import APIRouter, UploadFile, File, HTTPException
import csv
import io
from pathlib import Path
from openpyxl import load_workbook

router = APIRouter()

# DATA FOLDER
DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# LATEST UPLOADED DATASET
LATEST_UPLOAD_FILE = DATA_DIR / "latest_upload.csv"


@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):

    filename = file.filename.lower()

    if not filename.endswith((".csv", ".xlsx")):
        raise HTTPException(
            status_code=400,
            detail="Only CSV and XLSX files are allowed"
        )

    try:
        contents = await file.read()

        if not contents:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty"
            )

        # PROCESS CSV FILE
        if filename.endswith(".csv"):

            text_data = contents.decode("utf-8-sig")

            reader = csv.DictReader(
                io.StringIO(text_data)
            )

            rows = list(reader)
            columns = reader.fieldnames or []

        # PROCESS EXCEL FILE
        else:

            workbook = load_workbook(
                io.BytesIO(contents),
                read_only=True,
                data_only=True
            )

            sheet = workbook.active

            data = list(
                sheet.iter_rows(values_only=True)
            )

            if not data:
                raise ValueError("Excel file is empty")

            columns = [
                str(value) if value is not None else ""
                for value in data[0]
            ]

            rows = [
                dict(zip(columns, row))
                for row in data[1:]
            ]

            workbook.close()

        # VALIDATE DATA
        if not columns:
            raise ValueError("No column headers found")

        if not rows:
            raise ValueError("No data rows found")

        # SAVE LATEST UPLOADED DATASET AS CSV
        DATA_DIR.mkdir(parents=True, exist_ok=True)

        with open(
            LATEST_UPLOAD_FILE,
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as output_file:

            writer = csv.DictWriter(
                output_file,
                fieldnames=columns
            )

            writer.writeheader()
            writer.writerows(rows)

        # GENERATE PREVIEW
        preview = [
            {
                key: str(value) if value is not None else ""
                for key, value in row.items()
            }
            for row in rows[:5]
        ]

        return {
            "message": "File uploaded successfully",
            "filename": file.filename,
            "total_rows": len(rows),
            "total_columns": len(columns),
            "column_names": columns,
            "preview": preview
        }

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=400,
            detail=f"Could not process file: {str(e)}"
        )
