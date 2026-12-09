#!/usr/bin/env bash
# Rent & Wear - Java Servlet Web Server Launch Script for macOS / Linux

cd "$(dirname "$0")"

echo "========================================================"
echo "        RENT & WEAR - JAVA SERVLET WEB SERVER"
echo "========================================================"
echo ""

# 1. Check if Java is installed
if ! command -v java >/dev/null 2>&1; then
    echo "[ERROR] Java is not installed or not in your PATH!"
    echo "Please install Java (JDK 8 or higher)."
    exit 1
fi

# 2. Check if javac is installed and compile if available
if command -v javac >/dev/null 2>&1; then
    echo "[1/3] Compiling RentalServlet.java, DB.java, and AppServer.java..."
    javac -cp .:servlet-api.jar:sqlite-jdbc.jar *.java
    if [ $? -eq 0 ]; then
        echo "[OK] Compilation successful!"
    else
        echo "[WARNING] Recompilation failed, attempting to run existing class files..."
    fi
else
    echo "[1/3] Java compiler (javac) not found in PATH, using precompiled class files..."
fi
echo ""

# 3. Open browser
echo "[2/3] Opening browser at http://localhost:8080 ..."
if command -v open >/dev/null 2>&1; then
    (sleep 1 && open http://localhost:8080/index.html) &
elif command -v xdg-open >/dev/null 2>&1; then
    (sleep 1 && xdg-open http://localhost:8080/index.html) &
fi

# 4. Start the server
echo "[3/3] Starting Java Web Server on port 8080..."
echo ""
echo "========================================================"
echo " Server is Running Live at http://localhost:8080"
echo " Processing requests via: RentalServlet (HttpServlet)"
echo " Database: SQLite (rent_and_wear.db)"
echo ""
echo " • Home Page:        http://localhost:8080/index.html"
echo " • Authentication:   http://localhost:8080/auth.html"
echo " • Catalog:          http://localhost:8080/clothing.html"
echo " • Rental Form:      http://localhost:8080/rent.html"
echo " • Admin Bookings:   http://localhost:8080/rental?action=all"
echo ""
echo " • Database Prompt:  run ./open_db.sh"
echo ""
echo " Press Ctrl + C anytime to stop the server."
echo "========================================================"
echo ""

java -cp .:servlet-api.jar:sqlite-jdbc.jar AppServer
