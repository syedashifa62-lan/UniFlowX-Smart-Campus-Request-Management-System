"""
CampusFlow Storage
Safe JSON persistence with validation, defaults, and atomic writes.
"""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional

from models import Request, Staff, Resource, CATEGORIES


DATA_DIR = Path(__file__).parent / "data"


def _ensure_data_dir() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def _atomic_write(path: Path, data: Any) -> None:
    """Write JSON atomically via temp file + replace."""
    _ensure_data_dir()
    fd, tmp = tempfile.mkstemp(dir=str(DATA_DIR), suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, str(path))
    except Exception:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def _safe_load(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data
    except (json.JSONDecodeError, OSError, PermissionError) as e:
        raise RuntimeError(f"Failed to load {path.name}: {e}") from e


# ---------------------------------------------------------------------------
# Requests
# ---------------------------------------------------------------------------
def load_requests() -> List[Request]:
    path = DATA_DIR / "requests.json"
    raw = _safe_load(path, [])
    if not isinstance(raw, list):
        raise RuntimeError("requests.json must contain a JSON array")
    result = []
    for item in raw:
        try:
            req = Request.from_dict(item)
            errs = req.validate()
            if errs:
                continue  # skip invalid
            result.append(req)
        except Exception:
            continue
    return result


def save_requests(requests: List[Request]) -> None:
    path = DATA_DIR / "requests.json"
    data = [r.to_dict() for r in requests]
    _atomic_write(path, data)


# ---------------------------------------------------------------------------
# Staff
# ---------------------------------------------------------------------------
def load_staff() -> List[Staff]:
    path = DATA_DIR / "staff.json"
    raw = _safe_load(path, [])
    if not isinstance(raw, list):
        raise RuntimeError("staff.json must contain a JSON array")
    result = []
    for item in raw:
        try:
            s = Staff.from_dict(item)
            if not s.validate():
                result.append(s)
        except Exception:
            continue
    return result


def save_staff(staff_list: List[Staff]) -> None:
    path = DATA_DIR / "staff.json"
    data = [s.to_dict() for s in staff_list]
    _atomic_write(path, data)


# ---------------------------------------------------------------------------
# Resources
# ---------------------------------------------------------------------------
def load_resources() -> List[Resource]:
    path = DATA_DIR / "resources.json"
    raw = _safe_load(path, [])
    if not isinstance(raw, list):
        raise RuntimeError("resources.json must contain a JSON array")
    result = []
    for item in raw:
        try:
            r = Resource.from_dict(item)
            if not r.validate():
                result.append(r)
        except Exception:
            continue
    return result


def save_resources(resources: List[Resource]) -> None:
    path = DATA_DIR / "resources.json"
    data = [r.to_dict() for r in resources]
    _atomic_write(path, data)


# ---------------------------------------------------------------------------
# Campus Graph
# ---------------------------------------------------------------------------
def load_graph_data() -> Dict[str, Any]:
    path = DATA_DIR / "campus_graph.json"
    default = {
        "vertices": [
            "Main Gate", "Admin Block", "Library", "CS Department",
            "EE Department", "ME Department", "Cafeteria", "Hostel A",
            "Hostel B", "Sports Complex", "Auditorium", "Lab Complex",
            "Parking Lot", "Medical Center", "Student Center"
        ],
        "edges": [
            {"from": "Main Gate", "to": "Admin Block", "weight": 120},
            {"from": "Main Gate", "to": "Parking Lot", "weight": 80},
            {"from": "Admin Block", "to": "Library", "weight": 90},
            {"from": "Admin Block", "to": "Student Center", "weight": 70},
            {"from": "Library", "to": "CS Department", "weight": 60},
            {"from": "Library", "to": "Auditorium", "weight": 100},
            {"from": "CS Department", "to": "Lab Complex", "weight": 50},
            {"from": "CS Department", "to": "EE Department", "weight": 75},
            {"from": "EE Department", "to": "ME Department", "weight": 80},
            {"from": "ME Department", "to": "Sports Complex", "weight": 110},
            {"from": "Student Center", "to": "Cafeteria", "weight": 40},
            {"from": "Cafeteria", "to": "Hostel A", "weight": 150},
            {"from": "Hostel A", "to": "Hostel B", "weight": 60},
            {"from": "Hostel B", "to": "Medical Center", "weight": 90},
            {"from": "Sports Complex", "to": "Medical Center", "weight": 130},
            {"from": "Lab Complex", "to": "Auditorium", "weight": 85},
            {"from": "Parking Lot", "to": "Sports Complex", "weight": 140},
            {"from": "Admin Block", "to": "CS Department", "weight": 110},
        ],
    }
    return _safe_load(path, default)


def save_graph_data(data: Dict[str, Any]) -> None:
    path = DATA_DIR / "campus_graph.json"
    _atomic_write(path, data)


# ---------------------------------------------------------------------------
# Default sample data seeders
# ---------------------------------------------------------------------------
def ensure_sample_data() -> None:
    """Create sample data files if they do not exist."""
    _ensure_data_dir()

    req_path = DATA_DIR / "requests.json"
    if not req_path.exists():
        samples = [
            {
                "request_id": "REQ-1001",
                "student_id": "STU-2021-045",
                "category": "IT Support",
                "building": "CS Department",
                "room": "Lab-3",
                "description": "Projector not working in computer lab",
                "urgency": "High",
                "severity": "Major",
                "people_affected": 40,
                "submitted_at": "2026-10-18 09:15:00",
                "status": "In Progress",
                "priority": "High",
                "priority_score": 78.0,
                "is_emergency": False,
                "assigned_staff_id": "STF-003",
                "deadline": "2026-10-18 17:15:00",
                "history": [
                    {"status": "Created", "timestamp": "2026-10-18 09:15:00", "details": "Request submitted", "actor": "STU-2021-045"},
                    {"status": "Assigned", "timestamp": "2026-10-18 09:30:00", "details": "Assigned to STF-003", "actor": "System"},
                    {"status": "In Progress", "timestamp": "2026-10-18 10:00:00", "details": "Technician on site", "actor": "STF-003"},
                ],
                "resources_allocated": {"RES-PRJ-01": 1},
            },
            {
                "request_id": "REQ-1002",
                "student_id": "FAC-EE-012",
                "category": "Electrical",
                "building": "EE Department",
                "room": "Room-204",
                "description": "Power outlet sparking near whiteboard",
                "urgency": "Emergency",
                "severity": "Severe",
                "people_affected": 25,
                "submitted_at": "2026-10-19 14:20:00",
                "status": "Assigned",
                "priority": "Critical",
                "priority_score": 95.0,
                "is_emergency": True,
                "assigned_staff_id": "STF-001",
                "deadline": "2026-10-19 16:20:00",
                "history": [
                    {"status": "Created", "timestamp": "2026-10-19 14:20:00", "details": "Emergency request", "actor": "FAC-EE-012"},
                    {"status": "Assigned", "timestamp": "2026-10-19 14:25:00", "details": "Assigned to STF-001", "actor": "System"},
                ],
                "resources_allocated": {},
            },
            {
                "request_id": "REQ-1003",
                "student_id": "STU-2022-112",
                "category": "Cleaning",
                "building": "Library",
                "room": "Reading Hall",
                "description": "Spill near entrance needs cleaning",
                "urgency": "Medium",
                "severity": "Minor",
                "people_affected": 5,
                "submitted_at": "2026-10-20 08:00:00",
                "status": "Created",
                "priority": "Low",
                "priority_score": 28.0,
                "is_emergency": False,
                "assigned_staff_id": None,
                "deadline": "2026-10-22 08:00:00",
                "history": [
                    {"status": "Created", "timestamp": "2026-10-20 08:00:00", "details": "Request submitted", "actor": "STU-2022-112"},
                ],
                "resources_allocated": {},
            },
            {
                "request_id": "REQ-1004",
                "student_id": "STU-2020-078",
                "category": "Network",
                "building": "Hostel A",
                "room": "Block-C-12",
                "description": "Wi-Fi completely down on entire floor",
                "urgency": "High",
                "severity": "Major",
                "people_affected": 60,
                "submitted_at": "2026-10-17 20:30:00",
                "status": "Resolved",
                "priority": "High",
                "priority_score": 82.0,
                "is_emergency": False,
                "assigned_staff_id": "STF-004",
                "deadline": "2026-10-18 08:30:00",
                "resolved_at": "2026-10-18 07:45:00",
                "history": [
                    {"status": "Created", "timestamp": "2026-10-17 20:30:00", "details": "Request submitted", "actor": "STU-2020-078"},
                    {"status": "Assigned", "timestamp": "2026-10-17 21:00:00", "details": "Assigned to STF-004", "actor": "System"},
                    {"status": "In Progress", "timestamp": "2026-10-17 21:30:00", "details": "Diagnosing AP failure", "actor": "STF-004"},
                    {"status": "Resolved", "timestamp": "2026-10-18 07:45:00", "details": "Replaced faulty access point", "actor": "STF-004"},
                ],
                "resources_allocated": {},
            },
            {
                "request_id": "REQ-1005",
                "student_id": "FAC-CS-003",
                "category": "Classroom Equipment",
                "building": "CS Department",
                "room": "Lecture-1",
                "description": "Smart board touch not responding",
                "urgency": "Medium",
                "severity": "Moderate",
                "people_affected": 80,
                "submitted_at": "2026-10-19 11:00:00",
                "status": "Created",
                "priority": "Medium",
                "priority_score": 55.0,
                "is_emergency": False,
                "assigned_staff_id": None,
                "deadline": "2026-10-21 11:00:00",
                "history": [
                    {"status": "Created", "timestamp": "2026-10-19 11:00:00", "details": "Request submitted", "actor": "FAC-CS-003"},
                ],
                "resources_allocated": {},
            },
        ]
        _atomic_write(req_path, samples)

    staff_path = DATA_DIR / "staff.json"
    if not staff_path.exists():
        staff_samples = [
            {"staff_id": "STF-001", "name": "Ahmed Khan", "skills": ["Electrical", "Maintenance"], "location": "Admin Block", "available": True, "active_tasks": 1, "completed_tasks": 42},
            {"staff_id": "STF-002", "name": "Sara Malik", "skills": ["Cleaning", "Furniture"], "location": "Library", "available": True, "active_tasks": 0, "completed_tasks": 67},
            {"staff_id": "STF-003", "name": "Imran Ali", "skills": ["IT Support", "Network", "Classroom Equipment"], "location": "CS Department", "available": True, "active_tasks": 1, "completed_tasks": 55},
            {"staff_id": "STF-004", "name": "Fatima Noor", "skills": ["Network", "IT Support"], "location": "Lab Complex", "available": True, "active_tasks": 0, "completed_tasks": 38},
            {"staff_id": "STF-005", "name": "Hassan Raza", "skills": ["Plumbing", "Maintenance"], "location": "Hostel A", "available": False, "active_tasks": 2, "completed_tasks": 29},
            {"staff_id": "STF-006", "name": "Ayesha Siddiqui", "skills": ["Security", "Maintenance"], "location": "Main Gate", "available": True, "active_tasks": 0, "completed_tasks": 51},
            {"staff_id": "STF-007", "name": "Bilal Ahmed", "skills": ["Electrical", "IT Support"], "location": "EE Department", "available": True, "active_tasks": 0, "completed_tasks": 33},
        ]
        _atomic_write(staff_path, staff_samples)

    res_path = DATA_DIR / "resources.json"
    if not res_path.exists():
        res_samples = [
            {"resource_id": "RES-PC-01", "name": "Desktop Computers", "total": 50, "available": 42, "assigned": 8},
            {"resource_id": "RES-PRJ-01", "name": "Projectors", "total": 20, "available": 15, "assigned": 5},
            {"resource_id": "RES-CHR-01", "name": "Chairs", "total": 200, "available": 180, "assigned": 20},
            {"resource_id": "RES-PRT-01", "name": "Printers", "total": 15, "available": 12, "assigned": 3},
            {"resource_id": "RES-TB-01", "name": "Tables", "total": 80, "available": 70, "assigned": 10},
            {"resource_id": "RES-WB-01", "name": "Whiteboards", "total": 30, "available": 28, "assigned": 2},
            {"resource_id": "RES-AC-01", "name": "Portable AC Units", "total": 10, "available": 7, "assigned": 3},
        ]
        _atomic_write(res_path, res_samples)

    graph_path = DATA_DIR / "campus_graph.json"
    if not graph_path.exists():
        save_graph_data(load_graph_data())  # writes default
