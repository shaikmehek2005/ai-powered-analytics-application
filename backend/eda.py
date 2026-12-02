
from fastapi import APIRouter, UploadFile, File, HTTPException, Form
import csv
import io
from collections import Counter

router = APIRouter()


@router.post("/eda")
async def perform_eda(
    file: UploadFile = File(...),
    selected_city: str = Form("All"),
    selected_year: str = Form("All")
):
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a CSV file"
        )

    try:
        contents = await file.read()

        if not contents:
            raise ValueError("Uploaded file is empty")

        text_data = contents.decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(text_data))
        rows = list(reader)

        if not rows:
            raise ValueError("No records found in CSV")

        # Apply city filter
        if selected_city != "All":
            rows = [
                row for row in rows
                if row.get("City", "").strip() == selected_city
            ]

        # Apply joining year filter
        if selected_year != "All":
            rows = [
                row for row in rows
                if row.get("JoiningYear", "").strip() == selected_year
            ]

        if not rows:
            raise ValueError(
                "No employees found for the selected filters"
            )

        total_employees = len(rows)

        # Average age
        ages = []

        for row in rows:
            try:
                ages.append(float(row["Age"]))
            except (ValueError, TypeError, KeyError):
                continue

        average_age = (
            round(sum(ages) / len(ages), 2)
            if ages else None
        )

        # Distributions
        city_distribution = dict(Counter(
            row.get("City", "").strip()
            for row in rows if row.get("City", "").strip()
        ))

        education_distribution = dict(Counter(
            row.get("Education", "").strip()
            for row in rows if row.get("Education", "").strip()
        ))

        payment_distribution = dict(Counter(
            row.get("PaymentTier", "").strip()
            for row in rows if row.get("PaymentTier", "").strip()
        ))

        gender_distribution = dict(Counter(
            row.get("Gender", "").strip()
            for row in rows if row.get("Gender", "").strip()
        ))

        joining_year_distribution = dict(Counter(
            row.get("JoiningYear", "").strip()
            for row in rows if row.get("JoiningYear", "").strip()
        ))

        # Attrition
        attrition = Counter(
            row.get("LeaveOrNot", "").strip()
            for row in rows
        )

        employees_left = attrition.get("1", 0)
        employees_stayed = attrition.get("0", 0)

        attrition_percentage = round(
            (employees_left / total_employees) * 100, 2
        )

        return {
            "message": "EDA completed successfully",
            "filename": file.filename,
            "selected_city": selected_city,
            "selected_year": selected_year,
            "total_employees": total_employees,
            "average_employee_age": average_age,
            "city_distribution": city_distribution,
            "education_distribution": education_distribution,
            "payment_tier_distribution": payment_distribution,
            "gender_distribution": gender_distribution,
            "joining_year_distribution": joining_year_distribution,
            "employees_left": employees_left,
            "employees_stayed": employees_stayed,
            "attrition_percentage": attrition_percentage
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"EDA failed: {str(e)}"
        )
