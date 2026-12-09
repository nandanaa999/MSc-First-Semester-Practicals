#!/bin/bash
# Shell script for Mac/Linux to launch interactive Database prompt
cd "$(dirname "$0")"

if command -v sqlite3 >/dev/null 2>&1; then
    echo "Opening sqlite3 database prompt for rent_and_wear.db..."
    echo "Useful commands:"
    echo "  .tables                (List all tables)"
    echo "  .schema users          (Show users table schema)"
    echo "  SELECT * FROM users;   (View all users & passwords & roles)"
    echo "  SELECT * FROM rentals; (View all bookings)"
    echo "  .exit                  (Exit prompt)"
    echo ""
    sqlite3 rent_and_wear.db
else
    echo "sqlite3 CLI not found, launching universal Java DB Console..."
    java -cp .:sqlite-jdbc.jar DBConsole
fi
