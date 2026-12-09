# Rent & Wear – Online Clothing Rental Management System

Rent & Wear is a full-stack web application for renting ethnic and western occasion wear. It simplifies clothing reservations, inventory management, rental pricing and invoice generation.

Developed as part of the First Semester Web Technology Practical – MSc Data Science.

---

## ✨ Key Features

- Responsive clothing catalogue with 20 outfits
- Four categories: Dresses, Sarees, Suits and Sherwanis
- Customer registration and login
- Role-based access for customers and administrators
- Real-time size availability
- Prevention of duplicate size bookings
- Live rental price calculation
- ₹500 refundable security deposit
- Client-side and server-side form validation
- Booking tracking using reference ID or mobile number
- Customer booking history
- Downloadable PDF invoices
- Admin dashboard with category-wise filtering
- Revenue, average rental duration and deposit analytics

---

## 🛠️ Technologies Used

| Component | Technology |
|---|---|
| Frontend | HTML5, CSS3, JavaScript |
| Backend | Java, Java Servlets |
| Database | SQLite |
| Database Connectivity | JDBC |
| Server | Java HTTP Server |
| Session Management | HttpSession |
| Invoice Generation | Java-based PDF Generator |

---

## 🚀 How to Run on Windows

### 1. Prerequisites

- Java Development Kit (JDK)
- Java configured in the system PATH
- A web browser
- Servlet API and SQLite JDBC JAR files

### 2. Download the Project

Download the repository from GitHub and extract the ZIP file.

Open the Web-Technology folder.

### 3. Launch the Application

Double-click:

`run_project.bat`

The script compiles the Java source files and launches the application server.

### 4. Open the Website

Open your browser and visit:

http://localhost:8080

Keep the server terminal running while using the application.

---

## How to Run on macOS / Linux

Open the terminal in the project folder and execute:

```bash
bash run_project.sh
```

Visit http://localhost:8080 in your browser.

---

## 📂 Main Project Files

| File | Purpose |
|---|---|
| index.html | Home page |
| clothing.html | Clothing catalogue |
| auth.html | Login and registration |
| rent.html | Rental reservation form |
| style.css | Responsive styling |
| script.js | Validation and dynamic interactions |
| AppServer.java | Standalone application server |
| RentalServlet.java | Backend request processing |
| DB.java | Database connectivity and operations |
| DBConsole.java | Database administration |
| InvoicePdfGenerator.java | PDF invoice generation |
| rent_and_wear.db | SQLite database |
| WEB-INF/web.xml | Servlet configuration |
| run_project.bat | Windows execution script |
| run_project.sh | macOS/Linux execution script |

---

## 👥 User Roles

### Guest
- Browse clothing collections
- Check outfit availability
- Track existing bookings

### Customer
- Register and log in
- Select outfits and available sizes
- Calculate rental costs
- Confirm reservations
- View booking history
- Download PDF invoices

### Administrator
- View customer bookings
- Filter bookings by clothing category
- Monitor revenue and security deposits
- Analyse rental statistics

---

## 📊 Project Development Phases

- Phase I – Basic Web Interface and Data Input
- Phase II – Client–Server Data Flow
- Phase III – Data Handling and State Management
- Phase IV – Data Processing and Final Integration

---

## Academic Information

- Course: MSc Data Science
- Semester: First Semester
- Subject: Web Technology
- Project: Rent & Wear
- Academic Year: 2026–2027

---

*Look Great. Rent Smart.*
