# DriveStat

This web application can be used to track statistics of a vehicle, such as gas/energy consumption and trip data. It includes well-organized graphs and a monthly energy cost overview. The application is deployed at: **[https://drivestat.eduarddeleeuw.nl](https://drivestat.eduarddeleeuw.nl)**

## Installation

### Prerequisites

* Git
* Docker

### Setup

Clone the Docker project and navigate to the correct directory:
```bash
git clone https://github.com/EduarddeLeeuw/DriveStat.git
cd DriveStat
```

Create a .env file from the example template and set a strong SECRET_KEY:
```bash
cp .env.example .env
```

## Getting Started

First, build and start the containers:
```bash
docker compose up -d --build
```
 After that, the webserver should be running at http://localhost:8000.

 You can create an admin account in the terminal
 ```bash
docker compose exec drivestat python manage.py createsuperuser
```
After that, you can log in your admin account at http://localhost:8000/admin.

There you can create user accounts.

With a user account, you can add a vehicle, and start uploading your refuel/charging sessions.

This will create graphs and enable you to track the statistics of your vehicle.

 ## License

 The MIT License (MIT)

 Copyright  (c) Eduard de Leeuw 2026

 [LICENSE](LICENSE)
