USE Equipment_Rental_Management;

-- BUILT-IN FUNCTIONS
SELECT UPPER(Customer_Name) FROM Customer;
SELECT ROUND(AVG(Rental_Price_Per_Day), 2) FROM Equipment;
SELECT ABS(-100);

-- USER-DEFINED FUNCTION
DROP FUNCTION IF EXISTS Calculate_Rental_Days;
DELIMITER $$
CREATE FUNCTION Calculate_Rental_Days(start_date DATE, end_date DATE)
RETURNS INT
DETERMINISTIC
BEGIN
    RETURN DATEDIFF(end_date, start_date);
END$$
DELIMITER ;
SELECT Calculate_Rental_Days('2026-08-01', '2026-08-05') AS Rental_Days;

-- STORED PROCEDURES
DROP PROCEDURE IF EXISTS Get_Customer_Details;
DROP PROCEDURE IF EXISTS Get_Customer_Rentals;
DELIMITER $$
CREATE PROCEDURE Get_Customer_Details(IN p_Customer_ID INT)
BEGIN
    SELECT * FROM Customer WHERE Customer_ID = p_Customer_ID;
END$$

CREATE PROCEDURE Get_Customer_Rentals(IN p_Customer_ID INT)
BEGIN
    SELECT * FROM Rental WHERE Customer_ID = p_Customer_ID;
END$$
DELIMITER ;
CALL Get_Customer_Details(101);
CALL Get_Customer_Rentals(101);
