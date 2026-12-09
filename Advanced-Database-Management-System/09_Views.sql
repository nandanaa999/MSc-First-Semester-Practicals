USE Equipment_Rental_Management;

-- CREATE VIEW
CREATE OR REPLACE VIEW Rental_Details AS
SELECT r.Rental_ID, c.Customer_Name, e.Employee_Name,
       r.Rental_Date, r.Due_Date, r.Return_Date
FROM Rental r
INNER JOIN Customer c ON r.Customer_ID = c.Customer_ID
INNER JOIN Employee e ON r.Employee_ID = e.Employee_ID;
SELECT * FROM Rental_Details;

-- VIEW WITH WHERE CLAUSE
SELECT * FROM Rental_Details WHERE Rental_ID = 503;

-- MODIFY VIEW
CREATE OR REPLACE VIEW Rental_Details AS
SELECT r.Rental_ID, c.Customer_Name, e.Employee_Name,
       r.Rental_Date, r.Due_Date
FROM Rental r
INNER JOIN Customer c ON r.Customer_ID = c.Customer_ID
INNER JOIN Employee e ON r.Employee_ID = e.Employee_ID;
SELECT * FROM Rental_Details;

-- DELETE VIEW
DROP VIEW IF EXISTS Rental_Details;
