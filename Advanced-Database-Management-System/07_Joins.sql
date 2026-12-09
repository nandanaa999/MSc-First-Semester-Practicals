USE Equipment_Rental_Management;

-- PHASE 3: JOINS
-- INNER JOIN
SELECT c.Customer_ID, c.Customer_Name, r.Rental_ID, r.Rental_Date
FROM Customer c
INNER JOIN Rental r ON c.Customer_ID = r.Customer_ID;

-- LEFT JOIN
SELECT c.Customer_ID, c.Customer_Name, r.Rental_ID, r.Rental_Date
FROM Customer c
LEFT JOIN Rental r ON c.Customer_ID = r.Customer_ID;

-- MULTIPLE JOIN
SELECT r.Rental_ID, c.Customer_Name, e.Employee_Name, r.Rental_Date
FROM Rental r
INNER JOIN Customer c ON r.Customer_ID = c.Customer_ID
INNER JOIN Employee e ON r.Employee_ID = e.Employee_ID;

-- RIGHT JOIN
SELECT r.Rental_ID, r.Rental_Date, e.Employee_ID, e.Employee_Name
FROM Rental r
RIGHT JOIN Employee e ON r.Employee_ID = e.Employee_ID;

-- FULL OUTER JOIN simulation in MySQL
SELECT r.Rental_ID, r.Rental_Date, e.Employee_ID, e.Employee_Name
FROM Rental r
LEFT JOIN Employee e ON r.Employee_ID = e.Employee_ID
UNION
SELECT r.Rental_ID, r.Rental_Date, e.Employee_ID, e.Employee_Name
FROM Rental r
RIGHT JOIN Employee e ON r.Employee_ID = e.Employee_ID;
