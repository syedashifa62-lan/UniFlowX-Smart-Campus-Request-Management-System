# 🚀 UniFlowX — Smart Campus Request Management System

A Python-based desktop application designed to streamline campus service requests, staff assignments, resource management, and maintenance operations through an interactive graphical interface.

UniFlowX is a university-level **Data Structures and Algorithms (DSA) project** that combines practical campus management functionality with custom implementations of fundamental data structures and algorithms.

---

## 📌 Project Overview

UniFlowX provides a centralized platform for managing campus service requests efficiently. It enables administrators to submit and track requests, prioritize emergencies, assign suitable staff members, monitor service deadlines, manage resources, and explore campus routes.

The application features a Tkinter-based graphical interface, custom DSA implementations, and JSON-based data persistence.

## ✨ Key Features

### 1. Core Management Features

- **Request Submission:** Submit maintenance, IT, and facility-related requests with validation, automatic ID generation, and timestamps.
- **Automatic Priority Calculation:** Calculate request priorities based on urgency, severity, and the number of people affected.
- **Emergency Request Processing:** Prioritize emergency requests using a custom Max Heap.
- **Request Lifecycle Management:** Track requests through Created, Assigned, In Progress, Resolved, and Closed statuses.
- **Staff Assignment:** Recommend suitable available staff based on skill matching, workload, and shortest-path distance.
- **Request Searching and Sorting:** Search and organize requests using custom searching and sorting algorithms.
- **SLA Monitoring:** Track service deadlines and identify overdue requests.
- **Dashboard and Resource Inventory:** Monitor campus statistics, request activity, and resource availability.

### 2. Advanced DSA Features

- **Custom FIFO Queue:** Process normal requests in First-In, First-Out order.
- **Max Heap / Priority Queue:** Process high-priority and emergency requests first.
- **Hash Table:** Implement request-ID lookup using separate chaining and dynamic resizing.
- **Binary Search Tree (BST):** Support request insertion, searching, deletion, and recursive traversals.
- **Graph:** Represent campus locations using a weighted adjacency-list graph.
- **Dijkstra's Algorithm:** Calculate shortest paths between campus locations.
- **Linear Search:** Perform sequential data searching.
- **QuickSort and MergeSort:** Sort request records using custom sorting implementations.
- **Recursive Tree Traversals:** Demonstrate inorder, preorder, and postorder traversal.
- **DSA Performance Comparison Lab:** Compare algorithm execution times across different dataset sizes.

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Tkinter | Graphical user interface |
| JSON | Local data storage and persistence |
| Data Structures | Queue, Max Heap, Hash Table, BST, Graph |
| Algorithms | Dijkstra, QuickSort, MergeSort, Linear Search |
| unittest | Automated testing |

**External Dependencies:** Pillow is optional and used for application logo rendering. The core application uses Python's standard library.

---

## 📂 Project Structure

```text
UniFlowX/
│
├── main.py
├── gui.py
├── logic.py
├── dsa.py
├── models.py
├── storage.py
├── logo_icon.png
│
├── data/
│   ├── requests.json
│   ├── staff.json
│   ├── resources.json
│   └── campus_graph.json
│
├── tests/
│   └── test_dsa.py
│
├── .gitignore
└── README.md
```

---

## ⚙️ Installation and Execution

### Requirements

- Python 3.8 or later
- Tkinter (included with most standard Python installations)
- Pillow (optional, for application logo rendering)

### 1. Clone the Repository

```bash
git clone https://github.com/syedashifa62-lan/UniFlowX-Smart-Campus-Request-Management-System.git
```

### 2. Navigate to the Project Directory

```bash
cd UniFlowX-Smart-Campus-Request-Management-System
```

### 3. Install Optional Dependency

```bash
python -m pip install Pillow
```

This step is optional. The application can run without Pillow.

### 4. Run the Application

```bash
python main.py
```

The UniFlowX graphical interface will launch.

**Linux users:** If Tkinter is unavailable, install it using:

```bash
sudo apt install python3-tk
```

---

## 🔐 Demo Login Credentials

The application includes a demonstration login screen.

| Field | Demo Credentials |
|---|---|
| Email / Username | `ghania123@gmail.com` |
| Password | `gk1234` |

**Note:** These are hardcoded demonstration credentials intended for project evaluation. The application does not implement production-grade authentication or password security.

---

## 🧮 Data Structures and Algorithms

UniFlowX demonstrates the practical application of fundamental data structures and algorithms in a campus management environment.

| Data Structure / Algorithm | Application |
|---|---|
| FIFO Queue | Normal request processing |
| Max Heap | Priority-based emergency processing |
| Hash Table | Fast request-ID lookup |
| Binary Search Tree | Request indexing and searching |
| Graph | Campus location representation |
| Dijkstra's Algorithm | Shortest campus routes |
| Linear Search | Sequential request searching |
| QuickSort | Request sorting |
| MergeSort | Request sorting |
| Recursion | Tree traversal |

### Time Complexity Analysis

| Structure / Algorithm | Average Complexity | Worst-Case Complexity |
|---|---|---|
| FIFO Queue | O(1) enqueue / O(n) dequeue | O(n) dequeue |
| Max Heap | O(log n) insertion/extraction | O(n) heap construction |
| Hash Table | O(1) | O(n) |
| BST Search / Insert | O(log n) | O(n) |
| Dijkstra | O(V²) | O(V²) |
| Linear Search | O(n) | O(n) |
| QuickSort | O(n log n) | O(n²) |
| MergeSort | O(n log n) | O(n log n) |

*Complexities reflect the project's educational implementations.*

---

## 📊 Automatic Priority Calculation

UniFlowX calculates request priority using the following scoring formula:

```text
Score =
(Urgency Weight × 40)
+ (Severity Weight × 30)
+ (People Factor × 30)
```

### Priority Factors

- **Urgency Weight:** Low = 0.25, Medium = 0.5, High = 0.75, Emergency = 1.0
- **Severity Weight:** Minor = 0.25, Moderate = 0.5, Major = 0.75, Severe = 1.0
- **People Factor:** min(People Affected / 100, 1.0)

### Priority Thresholds

| Priority | Score |
|---|---|
| Critical | 80 or above, or Emergency urgency |
| High | 60–79.99 |
| Medium | 40–59.99 |
| Low | Below 40 |

**Important:** Emergency requests are always processed before non-emergency requests, regardless of their numerical score.

### SLA Deadlines

| Priority | Deadline |
|---|---|
| Critical | 2 hours |
| High | 8 hours |
| Medium | 48 hours |
| Low | 72 hours |

Deadlines are calculated from request submission time.

---

## 💾 JSON Data Persistence

UniFlowX uses JSON files for local application data storage.

Key features include:

- UTF-8 JSON-based storage.
- Atomic file writes using temporary files and `os.replace`.
- Data validation during loading.
- Safe sample data initialization when files are missing.
- Rebuilding derived data structures after loading and modifying requests.

All application data is stored locally in the `data/` directory.

---

## 🧪 Testing

The project includes an automated unit test suite covering its data structures, algorithms, and core application logic.

Run the tests using Python's built-in unittest framework:

```bash
python -m unittest discover -s tests -v
```

Alternatively:

```bash
python tests/test_dsa.py
```

### Test Coverage

- Queue operations and FIFO behavior.
- Max Heap extraction and priority tie-breaking.
- Hash Table lookup, collision handling, and resizing.
- BST insertion, searching, deletion, and traversals.
- Graph operations and Dijkstra's shortest path.
- QuickSort, MergeSort, and Linear Search.
- Request priority calculation.
- Application indexing and data consistency.

---

## ⚡ DSA Performance Comparison Lab

UniFlowX includes a performance comparison module to evaluate algorithm execution times.

The performance lab:

1. Generates datasets containing 100, 500, 1,000, and 5,000 records.
2. Executes each algorithm five times.
3. Measures execution time using Python's `time.perf_counter()`.
4. Calculates median execution times.
5. Displays performance comparisons within the graphical interface.

Performance results may vary depending on hardware, operating system, and execution environment.

---

## 🔮 Future Improvements

Potential future enhancements include:

- Balanced BST implementation using AVL or Red-Black Trees.
- Heap-based priority queue optimization for Dijkstra's algorithm.
- Multi-user support and concurrency management.
- Secure authentication and role-based access control.
- Expanded reporting and analytics.

---

## 👩‍💻 Project Information

| Category | Details |
|---|---|
| Project Name | UniFlowX |
| Project Type | Desktop-Based Smart Campus Request Management System |
| Programming Language | Python |
| Project Domain | Data Structures and Algorithms |
| GUI Framework | Tkinter |
| Data Storage | JSON |
| Testing Framework | unittest |

---

**UniFlowX — Making Campus Service Management Smarter and More Efficient.**
