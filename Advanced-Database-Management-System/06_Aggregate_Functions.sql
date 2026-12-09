USE Equipment_Rental_Management;

SELECT COUNT(*) AS Total_Customers FROM Customer;
SELECT COUNT(*) AS Total_Equipment FROM Equipment;
SELECT SUM(Amount) AS Total_Payment FROM Payment;
SELECT AVG(Rental_Price_Per_Day) AS Average_Rental_Price FROM Equipment;
SELECT MIN(Rental_Price_Per_Day) AS Minimum_Rental_Price FROM Equipment;
SELECT MAX(Rental_Price_Per_Day) AS Maximum_Rental_Price FROM Equipment;
