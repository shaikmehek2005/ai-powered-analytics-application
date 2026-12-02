
from fastapi import APIRouter, UploadFile, File, HTTPException
import csv
import io

router = APIRouter()

NUMERIC_COLUMNS = [
    "JoiningYear",
    "PaymentTier",
    "Age",
    "ExperienceInCurrentDomain",
    "LeaveOrNot"
]


@router.post("/clean")
async def clean_data(
    file: UploadFile = File(...),
    remove_duplicates: bool = False
):
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a CSV file"
        )

    contents = await file.read()

    if not contents:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty"
        )

    try:
        text_data = contents.decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(text_data))

        if not reader.fieldnames:
            raise ValueError("CSV file has no column headers")

        columns = reader.fieldnames
        rows = []

        for row in reader:
            cleaned_row = {
                key: value.strip() if value else ""
                for key, value in row.items()
                if key is not None
            }
            rows.append(cleaned_row)

        if not rows:
            raise ValueError("CSV file contains no data")

        original_rows = len(rows)

        missing_values = {
            column: sum(
                1 for row in rows
                if not row.get(column, "").strip()
            )
            for column in columns
        }

        invalid_numeric_values = {}

        for column in NUMERIC_COLUMNS:
            if column in columns:
                invalid_count = 0

                for row in rows:
                    value = row.get(column, "").strip()

                    if value:
                        try:
                            float(value)
                        except ValueError:
                            invalid_count += 1

                invalid_numeric_values[column] = invalid_count

        row_keys = [
            tuple(row.get(col, "") for col in columns)
            for row in rows
        ]

        duplicate_count = len(row_keys) - len(set(row_keys))

        if remove_duplicates:
            unique_rows = []
            seen = set()

            for row in rows:
                key = tuple(row.get(col, "") for col in columns)

                if key not in seen:
                    unique_rows.append(row)
                    seen.add(key)

            rows = unique_rows

        return {
            "message": "Data cleaning completed successfully",
            "filename": file.filename,
            "original_rows": original_rows,
            "cleaned_rows": len(rows),
            "total_columns": len(columns),
            "duplicate_rows_detected": duplicate_count,
            "duplicate_rows_removed": (
                duplicate_count if remove_duplicates else 0
            ),
            "missing_values": missing_values,
            "invalid_numeric_values": invalid_numeric_values,
            "cleaned_preview": rows[:5]
        }

    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=f"Data cleaning failed: {str(error)}"
        )
