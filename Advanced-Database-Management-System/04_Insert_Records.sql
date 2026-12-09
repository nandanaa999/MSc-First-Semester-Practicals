USE Equipment_Rental_Management;

-- Insert parent-table records first.
INSERT INTO Customer (Customer_ID, Customer_Name, Phone_Number, Email, Address) VALUES
(101, 'Arjun Nair', '0000003210', 'arjun@example.com', 'Mysore'),
(102, 'Meera Thomas', '0000003211', 'meera@example.com', 'Bangalore'),
(103, 'Rahul Menon', '0000003212', 'rahul@example.com', 'Kochi'),
(104, 'Ananya Rao', '0000003213', 'ananya@example.com', 'Chennai');

INSERT INTO Employee (Employee_ID, Employee_Name, Role, Phone_No) VALUES
(201, 'Kiran Kumar', 'Rental Manager', '0000002345'),
(202, 'Sneha Joseph', 'Rental Executive', '0000002346'),
(203, 'Vivek Sharma', 'Store Manager', '0000002347'),
(204, 'Priya Menon', 'Rental Executive', '0000002348');

INSERT INTO Category (Category_ID, Category_Name) VALUES
(301, 'Photography'),
(302, 'Computing'),
(303, 'Audio Equipment'),
(304, 'Construction Tools');

INSERT INTO Equipment (Equipment_ID, Equipment_Name, Category_ID, Brand, Rental_Price_Per_Day, Availability_Status) VALUES
(401, 'Professional DSLR Camera', 301, 'Canon', 1500.00, 'Available'),
(402, 'Business Laptop', 302, 'Dell', 900.00, 'Available'),
(403, 'Wireless Speaker System', 303, 'JBL', 1200.00, 'Rented'),
(404, 'Power Drill', 304, 'Bosch', 500.00, 'Available');

INSERT INTO Rental (Rental_ID, Customer_ID, Employee_ID, Rental_Date, Due_Date, Return_Date) VALUES
(501, 101, 201, '2026-08-01', '2026-08-04', '2026-08-04'),
(502, 102, 202, '2026-08-02', '2026-08-06', '2026-08-06'),
(503, 103, 203, '2026-08-03', '2026-08-09', NULL),
(504, 104, 204, '2026-08-04', '2026-08-08', '2026-08-08');

INSERT INTO Rental_Item (Rental_Item_ID, Rental_ID, Equipment_ID, Quantity) VALUES
(601, 501, 401, 1),
(602, 502, 402, 1),
(603, 503, 403, 1),
(604, 504, 404, 2);

INSERT INTO Payment (Payment_ID, Rental_ID, Amount, Payment_Method, Payment_Date, Payment_Status) VALUES
(701, 501, 4500.00, 'UPI', '2026-08-01', 'Paid'),
(702, 502, 3600.00, 'Card', '2026-08-02', 'Paid'),
(703, 503, 4800.00, 'Cash', '2026-08-03', 'Paid'),
(704, 504, 1000.00, 'UPI', '2026-08-04', 'Paid');

INSERT INTO Maintenance (Maintenance_ID, Equipment_ID, Maintenance_Date, Description, Cost) VALUES
(801, 401, '2026-07-15', 'Camera sensor cleaning', 800.00),
(802, 402, '2026-07-20', 'Laptop servicing', 1200.00),
(803, 403, '2026-07-25', 'Speaker inspection', 600.00),
(804, 404, '2026-07-29', 'Drill motor servicing', 450.00);

-- Check table structures and inserted records.
SHOW TABLES;
DESCRIBE Customer;
DESCRIBE Employee;
DESCRIBE Category;
DESCRIBE Equipment;
DESCRIBE Rental;
DESCRIBE Rental_Item;
DESCRIBE Payment;
DESCRIBE Maintenance;
SELECT * FROM Customer;
SELECT * FROM Employee;
SELECT * FROM Category;
SELECT * FROM Equipment;
SELECT * FROM Rental;
SELECT * FROM Rental_Item;
SELECT * FROM Payment;
SELECT * FROM Maintenance;
