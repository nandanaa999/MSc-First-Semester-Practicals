USE Equipment_Rental_Management;

-- PHASE 1: NORMALIZATION EXERCISE (separate practice tables)
DROP TABLE IF EXISTS Rental_3NF;
DROP TABLE IF EXISTS Customer_3NF;
DROP TABLE IF EXISTS City_3NF;
DROP TABLE IF EXISTS Rental_2NF;
DROP TABLE IF EXISTS Customer_2NF;
DROP TABLE IF EXISTS Customer_1NF;
DROP TABLE IF EXISTS Customer_UNF;

CREATE TABLE Customer_UNF (
    Customer_ID INT,
    Customer_Name VARCHAR(100),
    Email VARCHAR(100),
    City VARCHAR(50),
    State VARCHAR(50),
    Rental_ID VARCHAR(100),
    Rental_Date VARCHAR(100),
    Return_Date VARCHAR(100)
);

INSERT INTO Customer_UNF VALUES
(101, 'Ananya', 'ananya@example.com', 'Kochi', 'Kerala', '201,202', '2026-08-01,2026-08-10', '2026-08-05,2026-08-15'),
(102, 'Rahul', 'rahul@example.com', 'Bangalore', 'Karnataka', '203', '2026-08-05', '2026-08-08'),
(103, 'Sneha', 'sneha@example.com', 'Kochi', 'Kerala', '204,205', '2026-08-08,2026-08-12', '2026-08-10,2026-08-16'),
(104, 'Arjun', 'arjun@example.com', 'Chennai', 'Tamil Nadu', '206', '2026-08-09', '2026-08-12');

-- 1NF: one rental per row (atomic values).
CREATE TABLE Customer_1NF (
    Customer_ID INT,
    Customer_Name VARCHAR(100),
    Email VARCHAR(100),
    City VARCHAR(50),
    State VARCHAR(50),
    Rental_ID INT,
    Rental_Date DATE,
    Return_Date DATE,
    PRIMARY KEY (Customer_ID, Rental_ID)
);

INSERT INTO Customer_1NF VALUES
(101, 'Ananya', 'ananya@example.com', 'Kochi', 'Kerala', 201, '2026-08-01', '2026-08-05'),
(101, 'Ananya', 'ananya@example.com', 'Kochi', 'Kerala', 202, '2026-08-10', '2026-08-15'),
(102, 'Rahul', 'rahul@example.com', 'Bangalore', 'Karnataka', 203, '2026-08-05', '2026-08-08'),
(103, 'Sneha', 'sneha@example.com', 'Kochi', 'Kerala', 204, '2026-08-08', '2026-08-10'),
(103, 'Sneha', 'sneha@example.com', 'Kochi', 'Kerala', 205, '2026-08-12', '2026-08-16'),
(104, 'Arjun', 'arjun@example.com', 'Chennai', 'Tamil Nadu', 206, '2026-08-09', '2026-08-12');

-- 2NF: separate customer information from rental information.
CREATE TABLE Customer_2NF (
    Customer_ID INT PRIMARY KEY,
    Customer_Name VARCHAR(100),
    Email VARCHAR(100),
    City VARCHAR(50),
    State VARCHAR(50)
);
INSERT INTO Customer_2NF VALUES
(101, 'Ananya', 'ananya@example.com', 'Kochi', 'Kerala'),
(102, 'Rahul', 'rahul@example.com', 'Bangalore', 'Karnataka'),
(103, 'Sneha', 'sneha@example.com', 'Kochi', 'Kerala'),
(104, 'Arjun', 'arjun@example.com', 'Chennai', 'Tamil Nadu');

CREATE TABLE Rental_2NF (
    Rental_ID INT PRIMARY KEY,
    Customer_ID INT,
    Rental_Date DATE,
    Return_Date DATE,
    FOREIGN KEY (Customer_ID) REFERENCES Customer_2NF(Customer_ID)
);
INSERT INTO Rental_2NF VALUES
(201, 101, '2026-08-01', '2026-08-05'),
(202, 101, '2026-08-10', '2026-08-15'),
(203, 102, '2026-08-05', '2026-08-08'),
(204, 103, '2026-08-08', '2026-08-10'),
(205, 103, '2026-08-12', '2026-08-16'),
(206, 104, '2026-08-09', '2026-08-12');

-- 3NF: separate city/state information into its own table.
CREATE TABLE City_3NF (
    City_ID INT PRIMARY KEY,
    City VARCHAR(50),
    State VARCHAR(50)
);
INSERT INTO City_3NF VALUES
(1, 'Kochi', 'Kerala'),
(2, 'Bangalore', 'Karnataka'),
(3, 'Chennai', 'Tamil Nadu');

CREATE TABLE Customer_3NF (
    Customer_ID INT PRIMARY KEY,
    Customer_Name VARCHAR(100),
    Email VARCHAR(100),
    City_ID INT,
    FOREIGN KEY (City_ID) REFERENCES City_3NF(City_ID)
);
INSERT INTO Customer_3NF VALUES
(101, 'Ananya', 'ananya@example.com', 1),
(102, 'Rahul', 'rahul@example.com', 2),
(103, 'Sneha', 'sneha@example.com', 1),
(104, 'Arjun', 'arjun@example.com', 3);

CREATE TABLE Rental_3NF (
    Rental_ID INT PRIMARY KEY,
    Customer_ID INT,
    Rental_Date DATE,
    Return_Date DATE,
    FOREIGN KEY (Customer_ID) REFERENCES Customer_3NF(Customer_ID)
);
INSERT INTO Rental_3NF VALUES
(201, 101, '2026-08-01', '2026-08-05'),
(202, 101, '2026-08-10', '2026-08-15'),
(203, 102, '2026-08-05', '2026-08-08'),
(204, 103, '2026-08-08', '2026-08-10'),
(205, 103, '2026-08-12', '2026-08-16'),
(206, 104, '2026-08-09', '2026-08-12');

SELECT * FROM Customer_UNF;
SELECT * FROM Customer_1NF;
SELECT * FROM Customer_2NF;
SELECT * FROM Rental_2NF;
SELECT * FROM City_3NF;
SELECT * FROM Customer_3NF;
SELECT * FROM Rental_3NF;
