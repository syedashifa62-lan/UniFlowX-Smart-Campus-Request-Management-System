"""
CampusFlow Business Logic
Priority calculation, lifecycle, assignments, SLA, resources, queues.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

from models import (
    Request, Staff, Resource, HistoryEntry, now_iso, parse_datetime,
    CATEGORIES, STATUSES, PRIORITIES, URGENCY_LEVELS, SEVERITY_LEVELS,
)
from dsa import Queue, MaxHeap, HashTable, BST, Graph, dijkstra
from storage import (
    load_requests, save_requests, load_staff, save_staff,
    load_resources, save_resources, load_graph_data, save_graph_data,
    ensure_sample_data,
)


# ---------------------------------------------------------------------------
# Priority Scoring Formula (documented)
# ---------------------------------------------------------------------------
# score = (urgency_weight * 40) + (severity_weight * 30) + (people_factor * 30)
# urgency_weight: Low=0.25, Medium=0.5, High=0.75, Emergency=1.0
# severity_weight: Minor=0.25, Moderate=0.5, Major=0.75, Severe=1.0
# people_factor = min(people_affected / 100, 1.0)
#
# Thresholds:
#   Critical : score >= 80  OR urgency == Emergency
#   High     : 60 <= score < 80
#   Medium   : 40 <= score < 60
#   Low      : score < 40
#
# Emergency requests are ALWAYS treated as Critical and processed first,
# independent of the numeric score of non-emergency requests.

URGENCY_W = {"Low": 0.25, "Medium": 0.5, "High": 0.75, "Emergency": 1.0}
SEVERITY_W = {"Minor": 0.25, "Moderate": 0.5, "Major": 0.75, "Severe": 1.0}

# SLA deadlines (hours from submission)
SLA_HOURS = {
    "Critical": 2,
    "High": 8,
    "Medium": 48,
    "Low": 72,
}


def calculate_priority(urgency: str, severity: str, people_affected: int) -> Tuple[str, float, bool]:
    """Return (priority_label, score, is_emergency)."""
    is_emergency = urgency == "Emergency"
    u = URGENCY_W.get(urgency, 0.25)
    s = SEVERITY_W.get(severity, 0.25)
    p = min(max(people_affected, 1) / 100.0, 1.0)
    score = (u * 40) + (s * 30) + (p * 30)
    score = round(score, 2)

    if is_emergency or score >= 80:
        label = "Critical"
    elif score >= 60:
        label = "High"
    elif score >= 40:
        label = "Medium"
    else:
        label = "Low"
    return label, score, is_emergency


def compute_deadline(submitted_at: str, priority: str) -> str:
    dt = parse_datetime(submitted_at) or datetime.now()
    hours = SLA_HOURS.get(priority, 72)
    deadline = dt + timedelta(hours=hours)
    return deadline.strftime("%Y-%m-%d %H:%M:%S")


def is_overdue(req: Request) -> bool:
    if req.status in ("Resolved", "Closed"):
        return False
    if not req.deadline:
        return False
    dl = parse_datetime(req.deadline)
    if not dl:
        return False
    return datetime.now() > dl


# ---------------------------------------------------------------------------
# Application Core
# ---------------------------------------------------------------------------
class CampusFlowApp:
    """Central application state and business logic."""

    def __init__(self) -> None:
        ensure_sample_data()
        self.requests: List[Request] = []
        self.staff: List[Staff] = []
        self.resources: List[Resource] = []
        self.graph = Graph()

        # DSA structures
        self.hash_table = HashTable()
        self.bst = BST()
        self.normal_queue = Queue()
        self.priority_heap = MaxHeap()

        self._load_all()
        self._rebuild_indexes()

    # ----- Persistence -----
    def _load_all(self) -> None:
        self.requests = load_requests()
        self.staff = load_staff()
        self.resources = load_resources()
        gdata = load_graph_data()
        self.graph = Graph.from_dict(gdata)

    def _save_requests(self) -> bool:
        try:
            save_requests(self.requests)
            return True
        except Exception:
            return False

    def _save_staff(self) -> bool:
        try:
            save_staff(self.staff)
            return True
        except Exception:
            return False

    def _save_resources(self) -> bool:
        try:
            save_resources(self.resources)
            return True
        except Exception:
            return False

    def _save_graph(self) -> bool:
        try:
            save_graph_data(self.graph.to_dict())
            return True
        except Exception:
            return False

    def _rebuild_indexes(self) -> None:
        self.hash_table.clear()
        self.bst.clear()
        self.normal_queue.clear()
        self.priority_heap.clear()

        for req in self.requests:
            self.hash_table.put(req.request_id, req)
            self.bst.insert(req.request_id, req)
            if req.status in ("Created", "Assigned") and not req.is_emergency:
                # tie-breaker: earlier submission = smaller ordinal
                ts = parse_datetime(req.submitted_at)
                tie = ts.timestamp() if ts else 0.0
                self.priority_heap.insert(req.priority_score, tie, req.request_id)
                if req.status == "Created":
                    self.normal_queue.enqueue(req.request_id)

    # ----- Request Management -----
    def next_request_id(self) -> str:
        max_n = 1000
        for r in self.requests:
            try:
                n = int(r.request_id.split("-")[1])
                if n > max_n:
                    max_n = n
            except (IndexError, ValueError):
                pass
        return f"REQ-{max_n + 1}"

    def submit_request(
        self,
        student_id: str,
        category: str,
        building: str,
        room: str,
        description: str,
        urgency: str,
        severity: str,
        people_affected: int,
        request_id: Optional[str] = None,
    ) -> Tuple[bool, str, Optional[Request]]:
        rid = request_id or self.next_request_id()
        if self.hash_table.contains(rid):
            return False, f"Duplicate request ID: {rid}", None

        priority, score, is_em = calculate_priority(urgency, severity, people_affected)
        submitted = now_iso()
        deadline = compute_deadline(submitted, priority)

        req = Request(
            request_id=rid,
            student_id=student_id,
            category=category,
            building=building,
            room=room,
            description=description,
            urgency=urgency,
            severity=severity,
            people_affected=people_affected,
            submitted_at=submitted,
            status="Created",
            priority=priority,
            priority_score=score,
            is_emergency=is_em,
            deadline=deadline,
        )
        errs = req.validate()
        if errs:
            return False, "; ".join(errs), None

        self.requests.append(req)
        self.hash_table.put(rid, req)
        self.bst.insert(rid, req)
        if not is_em:
            ts = parse_datetime(submitted)
            tie = ts.timestamp() if ts else 0.0
            self.priority_heap.insert(score, tie, rid)
            self.normal_queue.enqueue(rid)

        ok = self._save_requests()
        msg = "Request submitted successfully." if ok else "Request created in memory but failed to save to disk."
        return True, msg, req

    def get_request(self, request_id: str) -> Optional[Request]:
        return self.hash_table.get(request_id)

    def search_requests(
        self,
        request_id: str = "",
        student_id: str = "",
        category: str = "",
        building: str = "",
        status: str = "",
    ) -> List[Request]:
        results = []
        for r in self.requests:
            if request_id and request_id.lower() not in r.request_id.lower():
                continue
            if student_id and student_id.lower() not in r.student_id.lower():
                continue
            if category and category != r.category:
                continue
            if building and building.lower() not in r.building.lower():
                continue
            if status and status != r.status:
                continue
            results.append(r)
        return results

    def sort_requests(self, by: str = "priority", reverse: bool = True) -> List[Request]:
        data = list(self.requests)
        if by == "priority":
            order = {"Critical": 4, "High": 3, "Medium": 2, "Low": 1}
            return sorted(data, key=lambda r: order.get(r.priority, 0), reverse=reverse)
        elif by == "date":
            return sorted(data, key=lambda r: r.submitted_at or "", reverse=reverse)
        elif by == "waiting":
            def wait_key(r: Request) -> float:
                ts = parse_datetime(r.submitted_at)
                return ts.timestamp() if ts else 0.0
            return sorted(data, key=wait_key, reverse=not reverse)  # oldest first if not reverse
        return data

    # ----- Lifecycle -----
    VALID_TRANSITIONS = {
        "Created": ["Assigned", "Closed"],
        "Assigned": ["In Progress", "Closed"],
        "In Progress": ["Resolved", "Closed"],
        "Resolved": ["Closed"],
        "Closed": [],
    }

    def transition_status(
        self, request_id: str, new_status: str, details: str = "", actor: str = "System"
    ) -> Tuple[bool, str]:
        req = self.get_request(request_id)
        if not req:
            return False, f"Request {request_id} not found"
        if new_status not in STATUSES:
            return False, f"Invalid status: {new_status}"
        allowed = self.VALID_TRANSITIONS.get(req.status, [])
        if new_status not in allowed:
            return False, f"Cannot transition from {req.status} to {new_status}"

        req.status = new_status
        req.history.append(HistoryEntry(status=new_status, timestamp=now_iso(), details=details, actor=actor))
        if new_status == "Resolved":
            req.resolved_at = now_iso()
            # free staff workload
            if req.assigned_staff_id:
                staff = self.get_staff(req.assigned_staff_id)
                if staff:
                    staff.active_tasks = max(0, staff.active_tasks - 1)
                    staff.completed_tasks += 1
                    self._save_staff()
            # release resources
            for rid, qty in list(req.resources_allocated.items()):
                self.release_resource(rid, qty)
            req.resources_allocated.clear()

        ok = self._save_requests()
        self._rebuild_indexes()
        return True, "Status updated." if ok else "Status updated in memory; save failed."

    # ----- Staff -----
    def get_staff(self, staff_id: str) -> Optional[Staff]:
        for s in self.staff:
            if s.staff_id == staff_id:
                return s
        return None

    def recommend_staff(self, req: Request) -> List[Tuple[Staff, float]]:
        """Return suitable staff sorted by (available, skill match, low workload, nearest)."""
        needed_skills = {req.category}
        # map category to skill
        cat_skill = {
            "IT Support": "IT Support",
            "Network": "Network",
            "Electrical": "Electrical",
            "Plumbing": "Plumbing",
            "Cleaning": "Cleaning",
            "Maintenance": "Maintenance",
            "Security": "Security",
            "Classroom Equipment": "Classroom Equipment",
            "Furniture": "Furniture",
        }
        skill = cat_skill.get(req.category, req.category)

        candidates = []
        for s in self.staff:
            if not s.available:
                continue
            if skill not in s.skills and req.category not in s.skills:
                continue
            # distance via Dijkstra
            dist, _ = dijkstra(self.graph, s.location, req.building)
            if dist is None:
                dist = 9999.0
            score = dist + (s.active_tasks * 50)  # lower better
            candidates.append((s, score))

        candidates.sort(key=lambda x: x[1])
        return candidates

    def assign_staff(self, request_id: str, staff_id: str) -> Tuple[bool, str]:
        req = self.get_request(request_id)
        if not req:
            return False, "Request not found"
        staff = self.get_staff(staff_id)
        if not staff:
            return False, "Staff not found"
        if not staff.available:
            return False, "Staff is not available"
        if req.status not in ("Created", "Assigned"):
            return False, f"Cannot assign when status is {req.status}"

        # unassign previous
        if req.assigned_staff_id and req.assigned_staff_id != staff_id:
            prev = self.get_staff(req.assigned_staff_id)
            if prev:
                prev.active_tasks = max(0, prev.active_tasks - 1)

        req.assigned_staff_id = staff_id
        staff.active_tasks += 1
        if req.status == "Created":
            req.status = "Assigned"
            req.history.append(HistoryEntry(
                status="Assigned", timestamp=now_iso(),
                details=f"Assigned to {staff.name} ({staff_id})", actor="System"
            ))

        self._save_requests()
        self._save_staff()
        self._rebuild_indexes()
        return True, f"Assigned to {staff.name}"

    # ----- Resources -----
    def get_resource(self, resource_id: str) -> Optional[Resource]:
        for r in self.resources:
            if r.resource_id == resource_id:
                return r
        return None

    def allocate_resource(self, resource_id: str, qty: int, request_id: Optional[str] = None) -> Tuple[bool, str]:
        res = self.get_resource(resource_id)
        if not res:
            return False, "Resource not found"
        if qty <= 0:
            return False, "Quantity must be positive"
        if res.available < qty:
            return False, f"Only {res.available} available"
        res.available -= qty
        res.assigned += qty
        if request_id:
            req = self.get_request(request_id)
            if req:
                req.resources_allocated[resource_id] = req.resources_allocated.get(resource_id, 0) + qty
                self._save_requests()
        ok = self._save_resources()
        return True, "Allocated." if ok else "Allocated in memory; save failed."

    def release_resource(self, resource_id: str, qty: int) -> Tuple[bool, str]:
        res = self.get_resource(resource_id)
        if not res:
            return False, "Resource not found"
        if qty <= 0:
            return False, "Quantity must be positive"
        if res.assigned < qty:
            return False, "Cannot release more than assigned"
        res.assigned -= qty
        res.available += qty
        ok = self._save_resources()
        return True, "Released." if ok else "Released in memory; save failed."

    # ----- Processing (Emergency first + Heap) -----
    def get_next_to_process(self) -> Optional[Request]:
        """Emergency first, then highest priority non-emergency."""
        # emergencies
        emergencies = [
            r for r in self.requests
            if r.is_emergency and r.status in ("Created", "Assigned")
        ]
        if emergencies:
            emergencies.sort(key=lambda r: r.submitted_at)
            return emergencies[0]

        # from heap, skip stale
        while not self.priority_heap.is_empty():
            score, tie, rid = self.priority_heap.extract_max()
            req = self.get_request(rid)
            if req and req.status in ("Created", "Assigned") and not req.is_emergency:
                return req
        return None

    # ----- Dashboard Metrics -----
    def dashboard_metrics(self) -> Dict[str, Any]:
        total = len(self.requests)
        pending = sum(1 for r in self.requests if r.status == "Created")
        in_progress = sum(1 for r in self.requests if r.status in ("Assigned", "In Progress"))
        resolved = sum(1 for r in self.requests if r.status in ("Resolved", "Closed"))
        emergency = sum(1 for r in self.requests if r.is_emergency and r.status not in ("Resolved", "Closed"))
        overdue = sum(1 for r in self.requests if is_overdue(r))

        by_priority = {p: 0 for p in PRIORITIES}
        by_status = {s: 0 for s in STATUSES}
        for r in self.requests:
            by_priority[r.priority] = by_priority.get(r.priority, 0) + 1
            by_status[r.status] = by_status.get(r.status, 0) + 1

        staff_workload = [
            {"id": s.staff_id, "name": s.name, "active": s.active_tasks, "available": s.available}
            for s in self.staff
        ]

        recent = sorted(self.requests, key=lambda r: r.submitted_at, reverse=True)[:8]
        critical_alerts = [r for r in self.requests if (r.priority == "Critical" or r.is_emergency) and r.status not in ("Resolved", "Closed")]
        overdue_list = [r for r in self.requests if is_overdue(r)]

        return {
            "total": total,
            "pending": pending,
            "in_progress": in_progress,
            "resolved": resolved,
            "emergency": emergency,
            "overdue": overdue,
            "by_priority": by_priority,
            "by_status": by_status,
            "staff_workload": staff_workload,
            "recent": recent,
            "critical_alerts": critical_alerts,
            "overdue_list": overdue_list,
            "normal_queue_len": self.normal_queue.size(),
            "heap_size": self.priority_heap.size(),
            "resources": self.resources,
        }

    # ----- Graph helpers -----
    def shortest_path(self, start: str, end: str) -> Tuple[Optional[float], List[str]]:
        return dijkstra(self.graph, start, end)

    def nearest_staff_for_request(self, request_id: str) -> Optional[Tuple[Staff, float, List[str]]]:
        req = self.get_request(request_id)
        if not req:
            return None
        recs = self.recommend_staff(req)
        if not recs:
            return None
        staff, _ = recs[0]
        dist, path = dijkstra(self.graph, staff.location, req.building)
        return staff, dist or 0.0, path
