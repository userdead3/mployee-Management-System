
# 👥 Employee Management System (EMS) — Hybrid Dashboard

A modern, high-performance Employee Management System built using a **C++ backend** for core data operations and a sleek **Python graphical user interface (GUI)** for seamless user interaction. 

The system utilizes a hybrid pipeline architecture where Python drives the visual workspace and communicates in real-time with an independent, compiled C++ linked-list engine.

---

## 🚀 Key Features

- **Tabbed Modern Workspace:** Fully customized interface powered by `CustomTkinter` with interactive tabs:
  - 📊 **Active Employee Directory:** Real-time data treeview listing all active employee nodes.
  - 🔍 **Lookup & Drop:** Query specific IDs instantly or purge records dynamically.
  - 📝 **Register Employee:** Fast form layout to write new profile nodes into memory.
- **Isolated Query Output Monitor:** Dedicated screen to observe detailed real-time pipeline outputs and execution feedback.
- **Pure Data Structure Backend:** Core operations (Add, List, Search, Delete) run natively on an efficient Singly Linked List architecture in C++.
- **Asynchronous Pipeline Communication:** Line-buffered, non-blocking standard I/O stream communication between Python and C++.

---

## 🛠️ Architecture Overview

The system is split cleanly into two independent layers:
1. **Frontend (`ems_gui.py`):** Handles visual representation, input styling, and state management via CustomTkinter.
2. **Backend Engine (`ems_engine.cpp`):** Manages dynamic memory allocation (`struct Node*`), record searching, and sequential data persistence.


```

+--------------------------+                  +----------------------------+
|    Python Frontend       |  -- (STDOUT) ->  |        C++ Engine          |
|     (ems_gui.py)         |  <- (STDIN)  --  |     (ems_engine.exe)       |
+--------------------------+                  +----------------------------+
| CustomTkinter Dashboard  |                  | Singly Linked List Layer   |
| Query Output Monitor     |                  | Raw Pointer Processing     |
+--------------------------+                  +----------------------------+

```

---

## 📦 Prerequisites & System Setup

Ensure you have a C++ compiler (like `g++` via MinGW on Windows) and Python 3 installed on your machine.

### 1. Install Python Dependencies
Install the required modern UI components library using pip:
```bash
pip install customtkinter

```

### 2. Project Directory Structure

Make sure your files are placed together in the same working folder:

```text
EMS_Project/
│
├── ems_engine.cpp    # C++ Backend Code
├── ems_gui.py        # Python Frontend UI Code
└── README.md         # Documentation File

```

---

## 💻 Compilation & Execution Guide

Follow these steps inside your Windows Terminal / VS Code Terminal to launch the application:

### Step 1: Compile the C++ Engine

Compile the native backend logic into an optimized executable binary:

```bash
g++ -O2 -o ems_engine.exe ems_engine.cpp

```

*Note: This command generates the `ems_engine.exe` file which the Python script automatically detects and attaches to.*

### Step 2: Run the Application

Launch the graphical workspace dashboard by running the Python control script:

```bash
python ems_gui.py

```

---

## 🔄 Protocol Communication Specification

The two processes speak over a customized text-based routing protocol via standard fields separated by a vertical pipe (`|`):

* **Command Formats Sent by Python:**
* `ADD|id|name|department|salary`
* `LIST`
* `SEARCH|id`
* `DELETE|id`
* `EXIT`


* **Response Tokens Expected from C++:**
* `OK|<message>` or `ERROR|<message>`
* `FOUND|id|name|department|salary` / `NOTFOUND`
* `EMP|id|name|department|salary`
* Every batch block finishes safely with an `END` string sentinel line.



---

## 📝 License

This project was developed for educational purposes to demonstrate process pipeline interaction and custom data structure implementations combining C++ and Python environments. Feel free to fork and scale!
