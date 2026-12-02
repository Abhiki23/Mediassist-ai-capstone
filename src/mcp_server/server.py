"""Module 4: MCP Server for PostgreSQL Access using the official MCP Python SDK (FastMCP).

AI Agents NEVER connect to PostgreSQL directly. They invoke these 13 standardized MCP tools.
"""
from __future__ import annotations

import json
from typing import Any, Dict, Optional

from mcp.server.fastmcp import FastMCP

from src.config import get_settings
from src.mcp_server.db import PostgresReadOnlyClient

settings = get_settings()
mcp = FastMCP(
    "MediAssist-PostgreSQL-MCP",
    host=settings.mcp_server_host,
    port=settings.mcp_server_port,
)

_db: Optional[PostgresReadOnlyClient] = None


def get_db() -> PostgresReadOnlyClient:
    global _db
    if _db is None:
        _db = PostgresReadOnlyClient()
    return _db


def _to_json(data: Any) -> str:
    return json.dumps(data, default=str, indent=2)


@mcp.tool()
def get_patient_history(patient_id: str) -> str:
    """Retrieve full patient demographics, admissions, diagnoses, and branch history."""
    db = get_db()
    patient = db.fetch_all(
        "SELECT * FROM patients WHERE patient_id = %s LIMIT 1", (patient_id,)
    )
    admissions = db.fetch_all(
        """
        SELECT a.admission_id, a.admission_date, a.discharge_date, a.diagnosis,
               d.department_name, b.branch_name, b.city
        FROM admissions a
        LEFT JOIN departments d ON a.department_id = d.department_id
        LEFT JOIN hospital_branches b ON a.branch_id = b.branch_id
        WHERE a.patient_id = %s
        ORDER BY a.admission_date DESC LIMIT 20
        """,
        (patient_id,),
    )
    return _to_json({"patient": patient, "admissions": admissions})


@mcp.tool()
def get_appointments(patient_id: Optional[str] = None, branch_name: Optional[str] = None, limit: int = 20) -> str:
    """Retrieve upcoming or recent doctor appointments filtered by patient_id or branch_name."""
    db = get_db()
    sql = """
        SELECT ap.appointment_id, ap.patient_id, ap.appointment_date, ap.status, ap.reason,
               doc.doctor_name, doc.specialty, dep.department_name, b.branch_name
        FROM appointments ap
        LEFT JOIN doctors doc ON ap.doctor_id = doc.doctor_id
        LEFT JOIN departments dep ON ap.department_id = dep.department_id
        LEFT JOIN hospital_branches b ON ap.branch_id = b.branch_id
        WHERE (%s IS NULL OR ap.patient_id = %s)
          AND (%s IS NULL OR b.branch_name ILIKE %s)
        ORDER BY ap.appointment_date DESC
        LIMIT %s
    """
    like_branch = f"%{branch_name}%" if branch_name else None
    rows = db.fetch_all(sql, (patient_id, patient_id, branch_name, like_branch, min(limit, 100)))
    return _to_json(rows)


@mcp.tool()
def get_lab_results(patient_id: str, abnormal_only: bool = False, limit: int = 25) -> str:
    """Retrieve clinical lab test results for a patient, optionally filtering for abnormal values."""
    db = get_db()
    sql = """
        SELECT lab_id, patient_id, test_name, result_value, unit, reference_range,
               is_abnormal, test_date
        FROM lab_results
        WHERE patient_id = %s
          AND (%s = FALSE OR is_abnormal = TRUE)
        ORDER BY test_date DESC
        LIMIT %s
    """
    return _to_json(db.fetch_all(sql, (patient_id, abnormal_only, min(limit, 100))))


@mcp.tool()
def get_billing_summary(patient_id: Optional[str] = None, insurance_provider: Optional[str] = None) -> str:
    """Retrieve billing totals, payment statuses, and insurance claim summaries."""
    db = get_db()
    if patient_id:
        rows = db.fetch_all(
            """
            SELECT bill_id, patient_id, total_amount, insurance_covered, patient_payable,
                   payment_status, billing_date
            FROM billing
            WHERE patient_id = %s
            ORDER BY billing_date DESC LIMIT 20
            """,
            (patient_id,),
        )
        return _to_json(rows)

    rows = db.fetch_all(
        """
        SELECT ip.provider_name, COUNT(b.bill_id) AS claim_count,
               SUM(b.total_amount) AS total_billed,
               SUM(b.insurance_covered) AS total_covered
        FROM billing b
        JOIN insurance_policies ip ON b.policy_id = ip.policy_id
        WHERE (%s IS NULL OR ip.provider_name ILIKE %s)
        GROUP BY ip.provider_name
        ORDER BY total_billed DESC
        LIMIT 25
        """,
        (insurance_provider, f"%{insurance_provider}%" if insurance_provider else None),
    )
    return _to_json(rows)


@mcp.tool()
def get_patient_summary(patient_id: str) -> str:
    """Aggregate a 360-degree patient snapshot: profile, latest labs, active prescriptions, and upcoming visits."""
    db = get_db()
    return _to_json(
        {
            "profile": db.fetch_all("SELECT * FROM patients WHERE patient_id = %s LIMIT 1", (patient_id,)),
            "latest_admissions": db.fetch_all(
                "SELECT * FROM admissions WHERE patient_id = %s ORDER BY admission_date DESC LIMIT 5",
                (patient_id,),
            ),
            "latest_labs": db.fetch_all(
                "SELECT * FROM lab_results WHERE patient_id = %s ORDER BY test_date DESC LIMIT 5",
                (patient_id,),
            ),
            "latest_prescriptions": db.fetch_all(
                "SELECT * FROM prescriptions WHERE patient_id = %s ORDER BY prescribed_date DESC LIMIT 5",
                (patient_id,),
            ),
        }
    )


@mcp.tool()
def get_prescriptions(patient_id: str, limit: int = 20) -> str:
    """Retrieve medication records prescribed to a patient."""
    db = get_db()
    rows = db.fetch_all(
        """
        SELECT pr.prescription_id, pr.medication_name, pr.dosage, pr.frequency,
               pr.duration_days, pr.prescribed_date, d.doctor_name
        FROM prescriptions pr
        LEFT JOIN doctors d ON pr.doctor_id = d.doctor_id
        WHERE pr.patient_id = %s
        ORDER BY pr.prescribed_date DESC
        LIMIT %s
        """,
        (patient_id, min(limit, 100)),
    )
    return _to_json(rows)


@mcp.tool()
def get_admissions(department_name: Optional[str] = None, year: Optional[int] = None, limit: int = 25) -> str:
    """Retrieve hospital admission records filtered by department name and/or year."""
    db = get_db()
    rows = db.fetch_all(
        """
        SELECT a.admission_id, a.patient_id, a.admission_date, a.discharge_date, a.diagnosis,
               d.department_name, b.branch_name, b.city
        FROM admissions a
        LEFT JOIN departments d ON a.department_id = d.department_id
        LEFT JOIN hospital_branches b ON a.branch_id = b.branch_id
        WHERE (%s IS NULL OR d.department_name ILIKE %s)
          AND (%s IS NULL OR EXTRACT(YEAR FROM a.admission_date) = %s)
        ORDER BY a.admission_date DESC
        LIMIT %s
        """,
        (department_name, f"%{department_name}%" if department_name else None, year, year, min(limit, 100)),
    )
    return _to_json(rows)


@mcp.tool()
def get_doctor_schedule(doctor_name: str, limit: int = 20) -> str:
    """Retrieve scheduled appointments for a specific doctor."""
    db = get_db()
    rows = db.fetch_all(
        """
        SELECT d.doctor_name, d.specialty, ap.appointment_date, ap.status, ap.patient_id, b.branch_name
        FROM appointments ap
        JOIN doctors d ON ap.doctor_id = d.doctor_id
        LEFT JOIN hospital_branches b ON ap.branch_id = b.branch_id
        WHERE d.doctor_name ILIKE %s
        ORDER BY ap.appointment_date DESC
        LIMIT %s
        """,
        (f"%{doctor_name}%", min(limit, 100)),
    )
    return _to_json(rows)


@mcp.tool()
def search_patients(query: str, limit: int = 15) -> str:
    """Search patients by name, city, or patient_id prefix."""
    db = get_db()
    like_q = f"%{query}%"
    rows = db.fetch_all(
        """
        SELECT patient_id, full_name, age, gender, city, blood_group
        FROM patients
        WHERE patient_id ILIKE %s OR full_name ILIKE %s OR city ILIKE %s
        LIMIT %s
        """,
        (like_q, like_q, like_q, min(limit, 50)),
    )
    return _to_json(rows)


@mcp.tool()
def search_lab_tests(test_name: str, abnormal_only: bool = True, limit: int = 25) -> str:
    """Search patients with specific lab tests (e.g., HbA1c, Troponin), optionally abnormal only."""
    db = get_db()
    rows = db.fetch_all(
        """
        SELECT l.patient_id, p.full_name, l.test_name, l.result_value, l.unit,
               l.reference_range, l.is_abnormal, l.test_date
        FROM lab_results l
        LEFT JOIN patients p ON l.patient_id = p.patient_id
        WHERE l.test_name ILIKE %s
          AND (%s = FALSE OR l.is_abnormal = TRUE)
        ORDER BY l.test_date DESC
        LIMIT %s
        """,
        (f"%{test_name}%", abnormal_only, min(limit, 100)),
    )
    return _to_json(rows)


@mcp.tool()
def search_doctors(specialty: Optional[str] = None, branch_name: Optional[str] = None, limit: int = 20) -> str:
    """Search doctors by specialty and/or hospital branch."""
    db = get_db()
    rows = db.fetch_all(
        """
        SELECT d.doctor_id, d.doctor_name, d.specialty, dep.department_name, b.branch_name, b.city
        FROM doctors d
        LEFT JOIN departments dep ON d.department_id = dep.department_id
        LEFT JOIN hospital_branches b ON d.branch_id = b.branch_id
        WHERE (%s IS NULL OR d.specialty ILIKE %s)
          AND (%s IS NULL OR b.branch_name ILIKE %s)
        LIMIT %s
        """,
        (
            specialty,
            f"%{specialty}%" if specialty else None,
            branch_name,
            f"%{branch_name}%" if branch_name else None,
            min(limit, 50),
        ),
    )
    return _to_json(rows)


@mcp.tool()
def get_insurance_details(patient_id: Optional[str] = None, provider_name: Optional[str] = None) -> str:
    """Retrieve insurance coverage policies and limits."""
    db = get_db()
    rows = db.fetch_all(
        """
        SELECT ip.policy_id, ip.provider_name, ip.plan_name, ip.coverage_limit, ip.copay_percent
        FROM insurance_policies ip
        LEFT JOIN patients p ON p.policy_id = ip.policy_id
        WHERE (%s IS NULL OR p.patient_id = %s)
          AND (%s IS NULL OR ip.provider_name ILIKE %s)
        LIMIT 25
        """,
        (patient_id, patient_id, provider_name, f"%{provider_name}%" if provider_name else None),
    )
    return _to_json(rows)


@mcp.tool()
def get_department_statistics(year: Optional[int] = None) -> str:
    """Analytical rollup: admissions and appointment volume grouped by department and hospital branch."""
    db = get_db()
    dept_admissions = db.fetch_all(
        """
        SELECT d.department_name, COUNT(a.admission_id) AS total_admissions
        FROM admissions a
        JOIN departments d ON a.department_id = d.department_id
        WHERE (%s IS NULL OR EXTRACT(YEAR FROM a.admission_date) = %s)
        GROUP BY d.department_name
        ORDER BY total_admissions DESC
        LIMIT 25
        """,
        (year, year),
    )
    branch_appointments = db.fetch_all(
        """
        SELECT b.branch_name, b.city, COUNT(ap.appointment_id) AS total_appointments
        FROM appointments ap
        JOIN hospital_branches b ON ap.branch_id = b.branch_id
        WHERE (%s IS NULL OR EXTRACT(YEAR FROM ap.appointment_date) = %s)
        GROUP BY b.branch_name, b.city
        ORDER BY total_appointments DESC
        LIMIT 20
        """,
        (year, year),
    )
    return _to_json(
        {"admissions_by_department": dept_admissions, "appointments_by_branch": branch_appointments}
    )


if __name__ == "__main__":
    if settings.mcp_transport == "stdio":
        mcp.run(transport="stdio")
    else:
        mcp.run(transport="sse")
