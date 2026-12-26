# Smart Traffic Optimization

## Machine Learning-Based Traffic Flow Optimization in Smart Cities

SmartTraffic is a B.Tech project designed to monitor traffic congestion, recommend better routes and optimize traffic signal timings in Bengaluru.

## Features

- Live traffic monitoring
- Best route recommendation
- Interactive route maps
- Machine learning-based congestion prediction
- Automatic weather monitoring
- Traffic incident detection
- Traffic hotspot identification
- Genetic Algorithm-based signal optimization
- Animated traffic signal simulation
- SQLite history management

## Technologies Used

- Python 3.11
- React
- Vite
- FastAPI
- Scikit-learn
- XGBoost
- Genetic Algorithm
- SQLite
- TomTom API
- Open-Meteo API
- Leaflet

## Installation Guide

### 1. Prerequisites

Install the following software:

- Python 3.11
- Node.js 24 LTS
- Git
- Visual Studio Code

### 2. Clone the Repository

Accept the GitHub collaborator invitation before cloning.

```powershell
git clone https://github.com/chiranth5525-coder/Smart_Traffic_Optimization.git
cd Smart_Traffic_Optimization
code .
```

### 3. Create a Python Virtual Environment

```powershell
py -3.11 -m venv .venv
```

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

### 4. Install Python Dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 5. Configure TomTom API Key

Create a free TomTom developer account:

https://developer.tomtom.com/

Copy the example environment file:

```powershell
Copy-Item backend/.env.example backend/.env
```

Open backend/.env and replace the placeholder with your own API key:

```env
TOMTOM_API_KEY=your_actual_api_key
```

Never upload your actual API key to GitHub.

### 6. Install Frontend Dependencies

```powershell
cd frontend
npm ci
cd ..
```

## Running the Application

Open two terminals in VS Code.

### Terminal 1 - Backend

From the main project folder:

```powershell
.\.venv\Scripts\Activate.ps1
python -m uvicorn main:app --app-dir backend --reload --host 127.0.0.1 --port 8000
```

Backend URL:

http://127.0.0.1:8000

API Documentation:

http://127.0.0.1:8000/docs

### Terminal 2 - Frontend

From the main project folder:

```powershell
cd frontend
npm run dev
```

### Open the Application

Open Chrome and visit:

http://localhost:5173

Keep both terminals running.

## Project Structure

```text
Smart_Traffic_Optimization/
├── backend/
├── data/
├── frontend/
├── models/
├── simulation/
├── training/
├── .gitignore
├── requirements.txt
└── README.md
```

## Machine Learning Models

- Linear Regression
- Random Forest
- XGBoost

Trained models are included in the repository. Retraining is not required for normal application usage.

## Dataset

Bangalore's Traffic Pulse

Source:
https://www.kaggle.com/datasets/preethamgouda/banglore-city-traffic-dataset

Dataset License: CC0 Public Domain

## Important Notes

- Internet access is required for live traffic, routing, weather and online maps.
- A valid TomTom API key is required.
- The SQLite database is created automatically.
- Each team member has independent local history records.
- Historical ML predictions are limited to supported dataset roads.
- Live hotspot coverage is partial.
- Signal optimization uses a mathematical simulation, not physical traffic signal control.
- SUMO is not required.
- The application runs locally.
- Installation on a fresh teammate laptop still needs verification.

## Updating the Project

To download the latest changes:

```powershell
git pull origin main
```

To upload your changes after reviewing them:

```powershell
git add .
git commit -m "Describe your changes"
git push origin main
```

## Project Purpose

Developed as a B.Tech academic project for intelligent traffic monitoring and traffic flow optimization in Bengaluru.
