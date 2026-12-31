# CSY3056 - Development Operations and Software Testing

## Project Overview
This project replicates an RPG Inventory Management System, drawing inspiration from The Elder Scrolls series, particularly Skyrim and Oblivion.

The system was developed as part of the CSY3056 assignment, combining a personal interest in RPG games with the opportunity to demonstrate DevOps principles and software testing practices.

The project focuses on the implementation of:

- Automated unit, system, regression and performance testing.

- Continuous Integration and Continuous Delivery through Jenkins.

- Containerisation using Docker.

- Automated release packaging and validation.

- Monitoring and feedback through Prometheus and JUnit reporting.

- Mandatory and optional quality gates, including security analysis using Bandit.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.12 | System development |
| SQLite | Database management |
| Pytest | Automated software testing |
| UV | Python environment and dependency management |
| Git and GitHub | Version control and source code management |
| Jenkins | CI/CD pipeline automation |
| Docker | Containerisation and consistent testing environments |
| Bandit | Static security analysis |
| JUnit XML | Automated test reporting |
| Prometheus | System monitoring and metrics |

## Installation and Setup

### Prerequisites

The following technologies are required depending on how the system is being executed:

- Python 3.12
- UV
- Git
- Docker Desktop (containerised testing)
- Jenkins (CI/CD pipeline)
- Prometheus (monitoring and feedback)

### Clone the Repository

Clone the GitHub repository and navigate to the project directory.

```bash
git clone https://github.com/NickLilley42069/CSY3056-RPG-Inv-Management.git
cd CSY3056-RPG-Inv-Management
```

### Install Dependencies

UV is used to manage the Python environment and project dependencies.

```powershell
uv sync
```

### Database Configuration

The system uses SQLite for database management. A separate test database is used to prevent automated testing from affecting the main inventory database.

Before executing tests locally, configure the database environment variable using PowerShell:

```powershell
$env:DATABASE_NAME = "test_inventory.db"
```

The Docker environment is already configured to use the test database.

## Running Automated Tests

Pytest is used to execute automated tests across the inventory
management, inventory capacity and equipment management modules,
alongside system, regression and performance testing.

Ensure that the test database has been configured before running
the tests.

### Run All Tests

```powershell
uv run python -m pytest -v
```

### Run Individual Test Files

Inventory Management:
```powershell
uv run python -m pytest tests/test_invManagement.py -v
```

Inventory Capacity:
```powershell
uv run python -m pytest tests/test_capacity.py -v
```

Equipment Management:
```powershell
uv run python -m pytest tests/test_equipment.py -v
```

System and Regression Testing:
```powershell
uv run python -m pytest tests/test_system.py -v
```

### Mandatory Tests

Execute all mandatory tests, excluding optional performance tests.

```powershell
uv run python -m pytest -m "not optional" -v
```

### Optional Tests

Execute the optional performance tests.

```powershell
uv run python -m pytest -m optional -v
```

### JUnit Reporting

Test results can be exported into JUnit XML format to provide
automated feedback and reporting.

```powershell
uv run python -m pytest -v --junitxml=reports/test-results.xml
```

The generated XML report contains individual test results,
execution times, failures, errors and skipped tests.

## Docker

Docker is used to provide a consistent and isolated environment
for executing automated tests.

### Build the Docker Image

```powershell
docker build -t rpg-inventory .
```

### Execute Mandatory Tests

```powershell
docker run --rm rpg-inventory python -m pytest -m "not optional" -v
```

### Execute Optional Tests

```powershell
docker run --rm rpg-inventory python -m pytest -m optional -v
```

### Security Analysis

Bandit is used to perform static security analysis across the
source code.

```powershell
docker run --rm rpg-inventory bandit -r src
```

The Dockerfile configures the Python environment, installs the
required testing dependencies and selects the test database.