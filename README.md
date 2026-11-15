# 🚀 ORBITIQUE Backend — Space Mission Simulation API

**FastAPI Backend for ORBITIQUE**

ORBITIQUE Backend is the API service powering the ORBITIQUE lunar and Martian outpost simulation, developed for the **2026 NASA Space Apps Challenge**.

It provides the mission management, resource tracking, base operations, building management, greenhouse operations, and mission progression functionality required by the simulation.

## 🌌 Overview

The backend manages the simulation's core operations and provides RESTful APIs for the frontend.

It handles mission creation, resource updates, building operations, crop planting, and mission status tracking.

## ✨ Key Features

- **Mission Management** — Create and manage simulation missions.
- **Base Management** — Manage outpost information and conditions.
- **Building Management** — Handle building operations and status.
- **Resource Management** — Track mission resources and availability.
- **Greenhouse Operations** — Manage crop planting and food production.
- **Mission Progression** — Process mission days and operational changes.
- **Dashboard API** — Provide mission summaries and resource information.

## 🛠️ Technology Stack

- Python
- FastAPI
- SQLModel
- SQLAlchemy
- SQLite
- Pydantic
- Uvicorn

## 🏗️ Project Structure

```text
Orbitique_BE/
├── app/
│   ├── api/
│   │   └── routes/
│   ├── core/
│   ├── db/
│   ├── models/
│   ├── schemas/
│   └── services/
├── .env
├── main.py
├── requirements.txt
└── README.md
```

*Update this structure to match the actual repository.*

## ⚙️ Getting Started

### Prerequisites

- Python 3.10+
- pip
- Git

### 1. Clone Repository

```bash
git clone YOUR_BACKEND_REPOSITORY_URL
```

Navigate to the project:

```bash
cd Orbitique_BE
```

### 2. Create Virtual Environment

```bash
python3 -m venv .venv
```

Activate the environment on Linux/macOS:

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run Backend Server

```bash
uvicorn main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

### 5. API Documentation

FastAPI automatically provides interactive API documentation.

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

ReDoc:

```text
http://127.0.0.1:8000/redoc
```

## 🔌 API Functionality

The backend exposes RESTful endpoints for:

| Module | Responsibility |
|---|---|
| Missions | Mission creation and management |
| Dashboard | Mission overview and summaries |
| Bases | Outpost management |
| Buildings | Infrastructure operations |
| Resources | Resource tracking |
| Greenhouse | Crop planting and management |
| Mission Progression | Daily simulation operations |

For detailed endpoint information, refer to the interactive Swagger documentation.

## 🗄️ Database

The application uses SQLite for data persistence, with SQLModel models to represent mission entities and their relationships.

## 🔗 Frontend Integration

The backend communicates with the ORBITIQUE Next.js frontend through REST APIs.

Frontend Repository: YOUR_FRONTEND_REPOSITORY_URL

## 🎯 Project Purpose

The backend supports an educational space simulation designed to help students understand the operational challenges of maintaining a sustainable lunar or Martian outpost.

## 🛰️ NASA Space Apps Challenge 2026

**Challenge:** Build a Junior Astronaut Mission Trainer

**Project:** ORBITIQUE

**Event:** Universal Event

## 📌 Project Status

Developed as part of the 2026 NASA Space Apps Challenge.