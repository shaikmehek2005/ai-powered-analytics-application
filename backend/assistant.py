
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from collections import Counter, defaultdict
from pathlib import Path
import csv

router = APIRouter(
    prefix="/assistant",
    tags=["AI Assistant"]
)

# DATASET LOCATIONS
DATA_DIR = Path(__file__).resolve().parent.parent / "data"

LATEST_UPLOAD_FILE = DATA_DIR / "latest_upload.csv"

DEFAULT_DATA_FILE = DATA_DIR / "Employee.csv"


class Question(BaseModel):
    question: str


# LOAD LATEST DATASET
def load_employee_data():

    if LATEST_UPLOAD_FILE.exists():
        data_file = LATEST_UPLOAD_FILE
    else:
        data_file = DEFAULT_DATA_FILE

    if not data_file.exists():
        raise FileNotFoundError("No employee dataset found")

    with open(data_file, "r", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        employees = list(reader)

    if not employees:
        raise ValueError("Employee dataset is empty")

    return employees, data_file.name


# SAFE NUMERIC CONVERSION
def get_number(value):

    try:
        return float(str(value).strip())
    except (ValueError, TypeError):
        return None


# CALCULATE ATTRITION BY CATEGORY
def calculate_attrition_by(employees, column):

    groups = defaultdict(lambda: {"total": 0, "left": 0})

    for row in employees:

        category = str(row.get(column, "") or "").strip()

        if not category:
            continue

        groups[category]["total"] += 1

        if str(row.get("LeaveOrNot", "")).strip() == "1":
            groups[category]["left"] += 1

    result = {}

    for category, values in groups.items():

        total = values["total"]
        left = values["left"]

        result[category] = {
            "total": total,
            "left": left,
            "attrition_rate": round(
                (left / total) * 100, 2
            ) if total else 0
        }

    return result


# FIND HIGHEST ATTRITION CATEGORY
def get_highest_attrition(breakdown):

    if not breakdown:
        return None

    return max(
        breakdown.items(),
        key=lambda item: item[1]["attrition_rate"]
    )


# AI ASSISTANT
@router.post("/ask")
def ask_question(data: Question):

    question = data.question.lower().strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Please enter a question"
        )

    try:

        employees, filename = load_employee_data()

        total = len(employees)

        left = sum(
            1 for row in employees
            if str(row.get("LeaveOrNot", "")).strip() == "1"
        )

        stayed = sum(
            1 for row in employees
            if str(row.get("LeaveOrNot", "")).strip() == "0"
        )

        ages = [
            get_number(row.get("Age"))
            for row in employees
        ]

        ages = [age for age in ages if age is not None]

        average_age = (
            sum(ages) / len(ages)
            if ages else None
        )

        city_counts = Counter(
            str(row.get("City", "") or "").strip()
            for row in employees
            if str(row.get("City", "") or "").strip()
        )

        gender_counts = Counter(
            str(row.get("Gender", "") or "").strip()
            for row in employees
            if str(row.get("Gender", "") or "").strip()
        )

        education_counts = Counter(
            str(row.get("Education", "") or "").strip()
            for row in employees
            if str(row.get("Education", "") or "").strip()
        )

        payment_counts = Counter(
            str(row.get("PaymentTier", "") or "").strip()
            for row in employees
            if str(row.get("PaymentTier", "") or "").strip()
        )

        city_attrition = calculate_attrition_by(
            employees, "City"
        )

        gender_attrition = calculate_attrition_by(
            employees, "Gender"
        )

        education_attrition = calculate_attrition_by(
            employees, "Education"
        )

        payment_attrition = calculate_attrition_by(
            employees, "PaymentTier"
        )

        experience_attrition = calculate_attrition_by(
            employees, "ExperienceInCurrentDomain"
        )

        attrition_rate = round(
            (left / total) * 100, 2
        ) if total else 0

        # QUESTION ANSWERS

        # AVERAGE AGE
        if "average age" in question:

            answer = (
                f"The average employee age is "
                f"{average_age:.2f} years."
                if average_age is not None
                else "Age information is unavailable."
            )

        # CITY-WISE ATTRITION
        elif (
            "city" in question
            and ("attrition" in question or "leaving" in question)
        ):

            highest = get_highest_attrition(city_attrition)

            if highest:
                answer = (
                    f"{highest[0]} has the highest city-wise "
                    f"attrition rate at "
                    f"{highest[1]['attrition_rate']}%. "
                    f"{highest[1]['left']} out of "
                    f"{highest[1]['total']} employees left."
                )
            else:
                answer = "City attrition information is unavailable."

        # GENDER-WISE ATTRITION
        elif (
            "gender" in question
            and ("attrition" in question or "leaving" in question)
        ):

            highest = get_highest_attrition(gender_attrition)

            if highest:
                answer = (
                    f"{highest[0]} employees have the highest "
                    f"attrition rate at "
                    f"{highest[1]['attrition_rate']}%."
                )
            else:
                answer = "Gender attrition information is unavailable."

        # EDUCATION-WISE ATTRITION
        elif (
            ("education" in question or "degree" in question)
            and ("attrition" in question or "leaving" in question)
        ):

            highest = get_highest_attrition(education_attrition)

            if highest:
                answer = (
                    f"{highest[0]} education group has the highest "
                    f"attrition rate at "
                    f"{highest[1]['attrition_rate']}%."
                )
            else:
                answer = "Education attrition information is unavailable."

        # PAYMENT-TIER ATTRITION
        elif (
            ("payment" in question or "tier" in question)
            and ("attrition" in question or "leaving" in question)
        ):

            highest = get_highest_attrition(payment_attrition)

            if highest:
                answer = (
                    f"Payment Tier {highest[0]} has the highest "
                    f"attrition rate at "
                    f"{highest[1]['attrition_rate']}%."
                )
            else:
                answer = "Payment tier information is unavailable."

        # EXPERIENCE-WISE ATTRITION
        elif (
            ("experience" in question or "domain" in question)
            and ("attrition" in question or "leaving" in question)
        ):

            highest = get_highest_attrition(experience_attrition)

            if highest:
                answer = (
                    f"Experience group {highest[0]} has the highest "
                    f"attrition rate at "
                    f"{highest[1]['attrition_rate']}%."
                )
            else:
                answer = "Experience attrition information is unavailable."

        # CITY EMPLOYEE COUNT
        elif (
            "city" in question
            and any(word in question for word in [
                "highest", "most", "maximum", "largest"
            ])
        ):

            if city_counts:
                highest = city_counts.most_common(1)[0]

                answer = (
                    f"{highest[0]} has the highest number of employees "
                    f"with {highest[1]} employees."
                )
            else:
                answer = "City information is unavailable."

        # GENDER DISTRIBUTION
        elif (
            "gender" in question
            and any(word in question for word in [
                "count", "number", "distribution", "how many"
            ])
        ):

            answer = "Gender distribution: " + ", ".join(
                f"{key}: {value}"
                for key, value in gender_counts.items()
            )

        # EDUCATION DISTRIBUTION
        elif (
            "education" in question
            and any(word in question for word in [
                "count", "number", "distribution", "how many"
            ])
        ):

            answer = "Education distribution: " + ", ".join(
                f"{key}: {value}"
                for key, value in education_counts.items()
            )

        # PAYMENT DISTRIBUTION
        elif (
            "payment" in question or "tier" in question
        ) and any(word in question for word in [
            "count", "number", "distribution", "how many"
        ]):

            answer = "Payment tier distribution: " + ", ".join(
                f"Tier {key}: {value}"
                for key, value in payment_counts.items()
            )

        # CITY DISTRIBUTION
        elif (
            "city" in question
            and any(word in question for word in [
                "count", "number", "distribution", "each"
            ])
        ):

            answer = "City distribution: " + ", ".join(
                f"{key}: {value}"
                for key, value in city_counts.items()
            )

        # RECOMMENDATIONS
        elif any(word in question for word in [
            "recommendation", "recommendations",
            "suggestion", "suggestions",
            "reduce attrition", "improve retention",
            "how to reduce", "improve employee retention"
        ]):

            highest_city = get_highest_attrition(city_attrition)
            highest_gender = get_highest_attrition(gender_attrition)
            highest_education = get_highest_attrition(education_attrition)
            highest_payment = get_highest_attrition(payment_attrition)

            recommendations = []

            if attrition_rate >= 30:
                recommendations.append(
                    "Review employee retention strategies because "
                    f"overall attrition is {attrition_rate}%."
                )
            else:
                recommendations.append(
                    "Continue monitoring employee retention "
                    "and maintain employee engagement."
                )

            if highest_city:
                recommendations.append(
                    f"Investigate workplace conditions and employee "
                    f"feedback in {highest_city[0]}, where attrition "
                    f"is {highest_city[1]['attrition_rate']}%."
                )

            if highest_gender:
                recommendations.append(
                    f"Understand the factors affecting "
                    f"{highest_gender[0]} employee retention."
                )

            if highest_education:
                recommendations.append(
                    f"Review employee experience and career opportunities "
                    f"for the {highest_education[0]} education group."
                )

            if highest_payment:
                recommendations.append(
                    f"Review compensation and benefits for Payment "
                    f"Tier {highest_payment[0]} employees."
                )

            answer = "Recommendations based on the uploaded dataset:\n" + "\n".join(
                f"{i + 1}. {item}"
                for i, item in enumerate(recommendations)
            )

        # OVERALL ATTRITION
        elif "attrition rate" in question or "overall attrition" in question:

            answer = (
                f"The overall employee attrition rate is "
                f"{attrition_rate}%."
            )

        # EMPLOYEES LEFT
        elif (
            "left" in question
            or "resigned" in question
            or "leave the company" in question
            or "left the company" in question
        ):

            answer = f"{left} employees left the company."

        # EMPLOYEES STAYED
        elif (
            "stayed" in question
            or "remaining" in question
            or "still working" in question
        ):

            answer = f"{stayed} employees stayed with the company."

        # TOTAL EMPLOYEES
        elif (
            "total" in question
            or "how many employees" in question
            or "number of employees" in question
        ):

            answer = f"There are {total} employees in the dataset."

        else:

            answer = (
                "I couldn't understand that question. "
                "You can ask about total employees, average age, "
                "city distribution, gender distribution, education, "
                "payment tiers, attrition rates, experience, "
                "or employee retention recommendations."
            )

        return {
            "question": data.question,
            "answer": answer,
            "filename": filename
        }

    except FileNotFoundError as e:

        raise HTTPException(
            status_code=404,
            detail=str(e)
        )

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Could not process question: {str(e)}"
        )


# ADVANCED EMPLOYEE INSIGHTS
@router.get("/insights")
def get_insights():

    try:

        employees, filename = load_employee_data()

        total = len(employees)

        left = sum(
            1 for row in employees
            if str(row.get("LeaveOrNot", "")).strip() == "1"
        )

        stayed = sum(
            1 for row in employees
            if str(row.get("LeaveOrNot", "")).strip() == "0"
        )

        ages = [
            get_number(row.get("Age"))
            for row in employees
        ]

        ages = [age for age in ages if age is not None]

        average_age = (
            round(sum(ages) / len(ages), 2)
            if ages else 0
        )

        city_counts = Counter(
            str(row.get("City", "") or "").strip()
            for row in employees
            if str(row.get("City", "") or "").strip()
        )

        gender_counts = Counter(
            str(row.get("Gender", "") or "").strip()
            for row in employees
            if str(row.get("Gender", "") or "").strip()
        )

        education_counts = Counter(
            str(row.get("Education", "") or "").strip()
            for row in employees
            if str(row.get("Education", "") or "").strip()
        )

        payment_counts = Counter(
            str(row.get("PaymentTier", "") or "").strip()
            for row in employees
            if str(row.get("PaymentTier", "") or "").strip()
        )

        city_attrition = calculate_attrition_by(
            employees, "City"
        )

        gender_attrition = calculate_attrition_by(
            employees, "Gender"
        )

        education_attrition = calculate_attrition_by(
            employees, "Education"
        )

        payment_attrition = calculate_attrition_by(
            employees, "PaymentTier"
        )

        experience_attrition = calculate_attrition_by(
            employees, "ExperienceInCurrentDomain"
        )

        attrition_rate = round(
            (left / total) * 100, 2
        ) if total else 0

        insights = []
        recommendations = []

        # CITY WITH HIGHEST EMPLOYEE COUNT
        if city_counts:

            top_city = city_counts.most_common(1)[0]

            insights.append(
                f"{top_city[0]} has the highest employee count "
                f"with {top_city[1]} employees."
            )

        # HIGHEST ATTRITION CITY
        highest_city = get_highest_attrition(city_attrition)

        if highest_city:

            insights.append(
                f"{highest_city[0]} has the highest city-level "
                f"attrition rate at "
                f"{highest_city[1]['attrition_rate']}%."
            )

        # OVERALL ATTRITION
        insights.append(
            f"The overall employee attrition rate is "
            f"{attrition_rate}%. {left} employees left and "
            f"{stayed} employees stayed."
        )

        # AVERAGE AGE
        if ages:

            insights.append(
                f"The average employee age is {average_age} years."
            )

        # OTHER ATTRITION BREAKDOWNS
        for label, breakdown in [
            ("Gender", gender_attrition),
            ("Education", education_attrition),
            ("Payment tier", payment_attrition),
            ("Experience", experience_attrition)
        ]:

            highest = get_highest_attrition(breakdown)

            if highest:

                insights.append(
                    f"{label}: {highest[0]} has the highest "
                    f"attrition rate at "
                    f"{highest[1]['attrition_rate']}%."
                )

        # RECOMMENDATIONS
        if attrition_rate >= 30:

            recommendations.append(
                "Review employee retention strategies because "
                "the overall attrition rate is relatively high."
            )

        else:

            recommendations.append(
                "Continue monitoring employee retention and "
                "identify opportunities to improve employee satisfaction."
            )

        if highest_city:

            recommendations.append(
                f"Investigate employee feedback and workplace "
                f"conditions in {highest_city[0]}, which has the "
                f"highest city-level attrition rate."
            )

        recommendations.append(
            "Compare employee experience, education, and payment "
            "tiers to understand which groups may need additional support."
        )

        highest_payment = get_highest_attrition(payment_attrition)

        if highest_payment:

            recommendations.append(
                f"Review compensation and benefits for Payment "
                f"Tier {highest_payment[0]} employees."
            )

        return {
            "filename": filename,
            "total_employees": total,
            "average_age": average_age,
            "employees_left": left,
            "employees_stayed": stayed,
            "attrition_rate": attrition_rate,
            "employees_by_city": dict(city_counts),
            "gender_distribution": dict(gender_counts),
            "education_distribution": dict(education_counts),
            "payment_tier_distribution": dict(payment_counts),
            "city_attrition": city_attrition,
            "gender_attrition": gender_attrition,
            "education_attrition": education_attrition,
            "payment_attrition": payment_attrition,
            "experience_attrition": experience_attrition,
            "insights": insights,
            "recommendations": recommendations
        }

    except FileNotFoundError as e:

        raise HTTPException(
            status_code=404,
            detail=str(e)
        )

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Could not generate insights: {str(e)}"
        )
