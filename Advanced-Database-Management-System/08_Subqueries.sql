USE Equipment_Rental_Management;

-- SUBQUERY
SELECT Equipment_Name, Rental_Price_Per_Day
FROM Equipment
WHERE Rental_Price_Per_Day > (SELECT AVG(Rental_Price_Per_Day) FROM Equipment);
