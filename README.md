# ParkEase — Parking Lot Management System

A web-based parking lot management application built as a BCA mini project. ParkEase helps an operator manage vehicle entry and exit, allocate parking spaces, view slot availability, calculate parking fees, and maintain vehicle records.

## Features

- **Vehicle entry:** Register a vehicle using its registration number and vehicle type.
- **Automatic slot allocation:** Assign the next available parking slot.
- **Parking floor plan:** View all 20 parking slots and their availability status.
- **Vehicle exit:** Find a parked vehicle, review its estimated fee, and process its exit.
- **Fee calculation:** Calculate parking charges using actual elapsed parking time.
- **Vehicle records:** View parking history and filter records by registration number or status.
- **Dashboard:** View parking capacity, occupied and available slots, and recent vehicle activity.

## Technology Stack

| Layer | Technology |
| --- | --- |
| Backend | Python, Flask |
| Database | SQLite |
| Frontend | HTML, CSS, JavaScript |
| Templating | Jinja |

## Parking Rates

| Vehicle type | Rate per hour |
| --- | ---: |
| Car | ₹30 |
| Bike | ₹15 |
| Scooter | ₹15 |
| Other | ₹20 |

The application calculates the fee proportionally from the actual elapsed parking time and rounds the result to two decimal places.

## Getting Started

### Prerequisites

- Python 3
- pip

### 1. Clone the repository

```bash
git clone https://github.com/Gunesh8055/parking-lot-management-system.git
cd parking-lot-management-system
```

### 2. Create and activate a virtual environment

**Linux / macOS / GitHub Codespaces**

```bash
python -m venv venv
source venv/bin/activate
```

**Windows PowerShell**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set the Flask secret key

The application reads its Flask secret key from the `SECRET_KEY` environment variable. Generate a value and set it in your terminal before starting the application.

**Linux / macOS / GitHub Codespaces**

```bash
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
```

**Windows PowerShell**

```powershell
$env:SECRET_KEY = python -c "import secrets; print(secrets.token_hex(32))"
```

Keep this value private. Do not commit secrets to GitHub.

### 5. Run the application

```bash
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser. In GitHub Codespaces, open the forwarded port 5000.

The SQLite database is created in the `instance/` directory when the application initializes. The application creates 20 parking slots (S01–S20) if they do not already exist.

## Project Structure

```text
parking-lot-management-system/
├── app.py
├── database.py
├── requirements.txt
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── vehicle_entry.html
│   ├── vehicle_exit.html
│   ├── parking_slots.html
│   └── vehicle_records.html
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
└── instance/
    └── parking.db   # created locally; not tracked by Git
```

## Scope and Limitations

ParkEase is an academic demonstration project intended for local development and learning. It does not currently include hardware sensors, automatic number-plate recognition, online payments, user authentication, or a production deployment configuration.

## Academic Project

Developed as a BCA mini project to practise web application development, database integration, CRUD operations, and application workflow implementation.

## Repository

[Gunesh8055/parking-lot-management-system](https://github.com/Gunesh8055/parking-lot-management-system)
