"""
CampusFlow Models
Data models for requests, staff, resources with validation and serialization.
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Any, Dict, List, Optional
import re


# Supported categories
CATEGORIES = [
    "IT Support",
    "Maintenance",
    "Cleaning",
    "Security",
    "Electrical",
    "Plumbing",
    "Network",
    "Classroom Equipment",
    "Furniture",
    "Other",
]

STATUSES = ["Created", "Assigned", "In Progress", "Resolved", "Closed"]

PRIORITIES = ["Low", "Medium", "High", "Critical"]

URGENCY_LEVELS = ["Low", "Medium", "High", "Emergency"]
SEVERITY_LEVELS = ["Minor", "Moderate", "Major", "Severe"]


def now_iso() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def parse_datetime(s: str) -> Optional[datetime]:
    try:
        return datetime.strptime(s, "%Y-%m-%d %H:%M:%S")
    except (ValueError, TypeError):
        return None


@dataclass
class HistoryEntry:
    status: str
    timestamp: str
    details: str = ""
    actor: str = "System"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "HistoryEntry":
        return cls(
            status=str(d.get("status", "")),
            timestamp=str(d.get("timestamp", now_iso())),
            details=str(d.get("details", "")),
            actor=str(d.get("actor", "System")),
        )


@dataclass
class Request:
    request_id: str
    student_id: str
    category: str
    building: str
    room: str
    description: str
    urgency: str
    severity: str
    people_affected: int
    submitted_at: str
    status: str = "Created"
    priority: str = "Low"
    priority_score: float = 0.0
    is_emergency: bool = False
    assigned_staff_id: Optional[str] = None
    deadline: Optional[str] = None
    resolved_at: Optional[str] = None
    history: List[HistoryEntry] = field(default_factory=list)
    resources_allocated: Dict[str, int] = field(default_factory=dict)

    def __post_init__(self):
        if not self.history:
            self.history = [
                HistoryEntry(
                    status="Created",
                    timestamp=self.submitted_at,
                    details="Request submitted",
                    actor=self.student_id,
                )
            ]
        self.is_emergency = self.urgency == "Emergency"

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["history"] = [h.to_dict() if isinstance(h, HistoryEntry) else h for h in self.history]
        return d

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "Request":
        hist = [HistoryEntry.from_dict(h) for h in d.get("history", [])]
        return cls(
            request_id=str(d.get("request_id", "")),
            student_id=str(d.get("student_id", "")),
            category=str(d.get("category", "")),
            building=str(d.get("building", "")),
            room=str(d.get("room", "")),
            description=str(d.get("description", "")),
            urgency=str(d.get("urgency", "Low")),
            severity=str(d.get("severity", "Minor")),
            people_affected=int(d.get("people_affected", 1)),
            submitted_at=str(d.get("submitted_at", now_iso())),
            status=str(d.get("status", "Created")),
            priority=str(d.get("priority", "Low")),
            priority_score=float(d.get("priority_score", 0.0)),
            is_emergency=bool(d.get("is_emergency", False)),
            assigned_staff_id=d.get("assigned_staff_id"),
            deadline=d.get("deadline"),
            resolved_at=d.get("resolved_at"),
            history=hist,
            resources_allocated=dict(d.get("resources_allocated", {})),
        )

    def validate(self) -> List[str]:
        errors: List[str] = []
        if not self.request_id or not re.match(r"^REQ-\d{4,}$", self.request_id):
            errors.append("Request ID must be in format REQ-XXXX (e.g. REQ-1001)")
        if not self.student_id or len(self.student_id) < 3:
            errors.append("Student/Faculty ID is required (min 3 chars)")
        if self.category not in CATEGORIES:
            errors.append(f"Category must be one of: {', '.join(CATEGORIES)}")
        if not self.building:
            errors.append("Building is required")
        if not self.room:
            errors.append("Room is required")
        if not self.description or len(self.description) < 5:
            errors.append("Description must be at least 5 characters")
        if self.urgency not in URGENCY_LEVELS:
            errors.append(f"Urgency must be one of: {', '.join(URGENCY_LEVELS)}")
        if self.severity not in SEVERITY_LEVELS:
            errors.append(f"Severity must be one of: {', '.join(SEVERITY_LEVELS)}")
        if not isinstance(self.people_affected, int) or self.people_affected < 1 or self.people_affected > 500:
            errors.append("People affected must be an integer between 1 and 500")
        if self.status not in STATUSES:
            errors.append(f"Status must be one of: {', '.join(STATUSES)}")
        return errors


@dataclass
class Staff:
    staff_id: str
    name: str
    skills: List[str]
    location: str
    available: bool = True
    active_tasks: int = 0
    completed_tasks: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "Staff":
        return cls(
            staff_id=str(d.get("staff_id", "")),
            name=str(d.get("name", "")),
            skills=list(d.get("skills", [])),
            location=str(d.get("location", "")),
            available=bool(d.get("available", True)),
            active_tasks=int(d.get("active_tasks", 0)),
            completed_tasks=int(d.get("completed_tasks", 0)),
        )

    def validate(self) -> List[str]:
        errors: List[str] = []
        if not self.staff_id:
            errors.append("Staff ID is required")
        if not self.name:
            errors.append("Name is required")
        if not self.skills:
            errors.append("At least one skill is required")
        if not self.location:
            errors.append("Location is required")
        return errors


@dataclass
class Resource:
    resource_id: str
    name: str
    total: int
    available: int
    assigned: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "Resource":
        return cls(
            resource_id=str(d.get("resource_id", "")),
            name=str(d.get("name", "")),
            total=int(d.get("total", 0)),
            available=int(d.get("available", 0)),
            assigned=int(d.get("assigned", 0)),
        )

    def validate(self) -> List[str]:
        errors: List[str] = []
        if not self.resource_id:
            errors.append("Resource ID required")
        if not self.name:
            errors.append("Name required")
        if self.total < 0 or self.available < 0 or self.assigned < 0:
            errors.append("Quantities cannot be negative")
        if self.available + self.assigned != self.total:
            errors.append("available + assigned must equal total")
        return errors
