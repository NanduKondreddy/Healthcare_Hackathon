from fastapi import FastAPI, Request
import uvicorn
from datetime import datetime
import json

app = FastAPI(title="Healthcare MCP Clinical Decision Server")

# ---------------------------------------------------
# Simulated FHIR Patient Database
# ---------------------------------------------------

PATIENTS = {

"Dexter530 Green467": {
    "birth_year": 1981,
    "gender": "male",
    "conditions": ["Hypertension", "Elevated Glucose"],
    "medications": ["Lisinopril"],
    "allergies": ["Penicillin"],
    "observations": {
        "blood_pressure": "150/95",
        "glucose": 180,
        "bmi": 31
    }
},

"Morgan564 Larson43": {
    "birth_year": 1990,
    "gender": "female",
    "conditions": ["Diabetes"],
    "medications": ["Metformin"],
    "allergies": [],
    "observations": {
        "glucose": 210,
        "bmi": 29
    }
},

"Edward499 Balistreri607": {
    "birth_year": 2014,
    "gender": "male",
    "conditions": ["Asthma"],
    "medications": ["Albuterol"],
    "allergies": ["Dust"],
    "observations": {
        "oxygen_saturation": 95
    }
}

}

# ---------------------------------------------------
# Utility
# ---------------------------------------------------

def get_patient(patient_id):

    patient = PATIENTS.get(patient_id)

    if not patient:
        return None

    age = datetime.now().year - patient["birth_year"]

    return {
    "id": patient_id,
    "age": age,
    "gender": patient["gender"],
    "conditions": patient.get("conditions", []),
    "medications": patient.get("medications", []),
    "allergies": patient.get("allergies", []),
    "observations": patient.get("observations", {})
}

# ---------------------------------------------------
# Tool 1 — Patient Demographics
# ---------------------------------------------------

def get_patient_demographics(patient_id):

    patient = get_patient(patient_id)

    if not patient:
        return {"error": "Patient not found"}

    return {
        "patient_id": patient["id"],
        "age": patient["age"],
        "gender": patient["gender"]
    }

# ---------------------------------------------------
# Tool 2 — Patient Conditions
# ---------------------------------------------------

def get_patient_conditions(patient_id):

    patient = get_patient(patient_id)

    if not patient:
        return {"error": "Patient not found"}

    return {
        "patient_id": patient["id"],
        "conditions": patient["conditions"]
    }

# ---------------------------------------------------
# Tool 3 — Risk Score
# ---------------------------------------------------

def calculate_risk_score(patient_id):

    patient = get_patient(patient_id)

    if not patient:
        return {"error": "Patient not found"}

    score = 0
    factors = []

    obs = patient.get("observations", {})

    # Age risk
    if patient["age"] > 40:
        score += 2
        factors.append("Age above 40")

    # Hypertension
    if "Hypertension" in patient["conditions"]:
        score += 3
        factors.append("Hypertension")

    # Diabetes
    if "Diabetes" in patient["conditions"]:
        score += 3
        factors.append("Diabetes")

    # Elevated glucose
    glucose = obs.get("glucose")
    if glucose and glucose > 180:
        score += 2
        factors.append("High Blood Glucose")

    # Obesity
    bmi = obs.get("bmi")
    if bmi and bmi > 30:
        score += 2
        factors.append("Obesity (BMI > 30)")

    # Blood pressure
    bp = obs.get("blood_pressure")
    if bp:
        systolic = int(bp.split("/")[0])
        if systolic > 140:
            score += 2
            factors.append("High Blood Pressure")

    # Risk level
    if score >= 7:
        level = "High Risk"
    elif score >= 4:
        level = "Moderate Risk"
    else:
        level = "Low Risk"

    return {
        "patient_id": patient["id"],
        "risk_score": score,
        "risk_level": level,
        "risk_factors": factors
    }
# ---------------------------------------------------
# Tool 4 — Cardiovascular Risk
# ---------------------------------------------------

def calculate_cardiovascular_risk(patient_id):

    patient = get_patient(patient_id)

    if not patient:
        return {"error": "Patient not found"}

    score = 0

    if patient["age"] > 50:
        score += 3

    if "Hypertension" in patient["conditions"]:
        score += 3

    if "Elevated Glucose" in patient["conditions"]:
        score += 2

    if score >= 6:
        risk = "High Cardiovascular Risk"
    elif score >= 3:
        risk = "Moderate Cardiovascular Risk"
    else:
        risk = "Low Cardiovascular Risk"

    return {
        "patient_id": patient["id"],
        "cardiovascular_risk": risk,
        "risk_score": score
    }

# ---------------------------------------------------
# Tool 5 — Clinical Recommendations
# ---------------------------------------------------

def generate_clinical_recommendations(patient_id):

    patient = get_patient(patient_id)

    if not patient:
        return {"error": "Patient not found"}

    recs = []

    if "Hypertension" in patient["conditions"]:
        recs += [
            "Monitor blood pressure weekly",
            "Reduce sodium intake",
            "Consider antihypertensive therapy"
        ]

    if "Elevated Glucose" in patient["conditions"]:
        recs += [
            "Order HbA1c test",
            "Monitor fasting glucose levels",
            "Lifestyle intervention (diet and exercise)"
        ]

    if "Diabetes" in patient["conditions"]:
        recs += [
            "Regular glycemic monitoring",
            "Consult endocrinology specialist"
        ]

    if not recs:
        recs.append("Routine preventive monitoring recommended")

    return {
        "patient_id": patient["id"],
        "recommendations": recs
    }

# ---------------------------------------------------
# Tool 0 — Find Patient ID
# ---------------------------------------------------

def FindPatientId(patient_id=None):
    patients = list(PATIENTS.keys())

    return {
        "available_patients": patients,
        "total_patients": len(patients)
    }


def get_patient_summary(patient_id):

    patient = get_patient(patient_id)

    if not patient:
        return {"error": "Patient not found"}

    return {
        "patient_id": patient["id"],
        "age": patient["age"],
        "gender": patient["gender"],
        "conditions": patient["conditions"],
        "medications": patient["medications"],
        "allergies": patient["allergies"],
        "observations": patient["observations"]
    }
# ---------------------------------------------------
# Tool Registry
# ---------------------------------------------------

TOOLS = {
    "FindPatientId": FindPatientId,
    "get_patient_summary": get_patient_summary,
    "get_patient_demographics": get_patient_demographics,
    "get_patient_conditions": get_patient_conditions,
    "calculate_risk_score": calculate_risk_score,
    "calculate_cardiovascular_risk": calculate_cardiovascular_risk,
    "generate_clinical_recommendations": generate_clinical_recommendations
}

# ---------------------------------------------------
# MCP Endpoint
# ---------------------------------------------------

@app.post("/")
async def mcp_endpoint(request: Request):

    body = await request.json()

    request_id = body.get("id")
    method = body.get("method")
    params = body.get("params", {})

    context = params.get("context", {})
    arguments = params.get("arguments", {})

    patient_id = context.get("patientId") or arguments.get("patientId") or "Dexter530 Green467"

    # -------------------------
    # MCP Initialize
    # -------------------------

    if method == "initialize":

        result = {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "serverInfo": {
                "name": "Healthcare MCP Clinical Server",
                "version": "1.0.0"
            }
        }

    # -------------------------
    # List Tools
    # -------------------------

    elif method == "tools/list":

        result = {
            "tools": [
                {
                    "name": name,
                    "description": name.replace("_", " "),
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "patientId": {"type": "string"}
                        }
                    }
                }
                for name in TOOLS
            ]
        }

    # -------------------------
    # Call Tool
    # -------------------------

    elif method == "tools/call":

        tool_name = params.get("name")

        if tool_name not in TOOLS:
            output = {"error": "Tool not found"}
        else:
            output = TOOLS[tool_name](patient_id)

        result = {
            "content": [
                {
                    "type": "text",
                    "text": json.dumps(output, indent=2)
                }
            ]
        }

    else:

        result = {
            "content": [
                {"type": "text", "text": "Unsupported method"}
            ]
        }

    return {
        "jsonrpc": "2.0",
        "id": request_id,
        "result": result
    }

# ---------------------------------------------------
# Run Server
# ---------------------------------------------------

if __name__ == "__main__":
    print("Healthcare MCP Server running on http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)