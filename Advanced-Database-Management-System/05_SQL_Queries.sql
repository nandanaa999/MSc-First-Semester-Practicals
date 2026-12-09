USE Equipment_Rental_Management;

-- PHASE 2: NULL HANDLING, CONSTRAINTS AND DATA RETRIEVAL
SELECT * FROM Customer
WHERE Customer_ID IS NULL OR Customer_Name IS NULL OR Email IS NULL;

SELECT * FROM Employee WHERE Employee_ID IS NULL;

SELECT * FROM Customer;
SELECT Customer_Name, Email FROM Customer;
SELECT * FROM Equipment WHERE Rental_Price_Per_Day > 1000;
SELECT * FROM Customer ORDER BY Customer_Name ASC;
