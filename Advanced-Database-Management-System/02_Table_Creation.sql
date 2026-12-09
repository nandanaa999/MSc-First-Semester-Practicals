USE Equipment_Rental_Management;

-- Drop child tables first so the script can be rerun.
DROP TABLE IF EXISTS Maintenance;
DROP TABLE IF EXISTS Payment;
DROP TABLE IF EXISTS Rental_Item;
DROP TABLE IF EXISTS Rental;
DROP TABLE IF EXISTS Equipment;
DROP TABLE IF EXISTS Category;
DROP TABLE IF EXISTS Employee;
DROP TABLE IF EXISTS Customer;

CREATE TABLE Customer (
    Customer_ID INT PRIMARY KEY,
    Customer_Name VARCHAR(100) NOT NULL,
    Phone_Number VARCHAR(15) UNIQUE,
    Email VARCHAR(100) UNIQUE,
    Address VARCHAR(255)
) ENGINE=InnoDB;

CREATE TABLE Employee (
    Employee_ID INT PRIMARY KEY,
    Employee_Name VARCHAR(100) NOT NULL,
    Role VARCHAR(50) NOT NULL,
    Phone_No VARCHAR(15) UNIQUE
) ENGINE=InnoDB;

CREATE TABLE Category (
    Category_ID INT PRIMARY KEY,
    Category_Name VARCHAR(50) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE Equipment (
    Equipment_ID INT PRIMARY KEY,
    Equipment_Name VARCHAR(100) NOT NULL,
    Category_ID INT,
    Brand VARCHAR(50) NOT NULL,
    Rental_Price_Per_Day DECIMAL(10,2) NOT NULL,
    Availability_Status VARCHAR(20) NOT NULL,
    FOREIGN KEY (Category_ID) REFERENCES Category(Category_ID)
) ENGINE=InnoDB;

CREATE TABLE Rental (
    Rental_ID INT PRIMARY KEY,
    Customer_ID INT,
    Employee_ID INT,
    Rental_Date DATE NOT NULL,
    Due_Date DATE NOT NULL,
    Return_Date DATE,
    FOREIGN KEY (Customer_ID) REFERENCES Customer(Customer_ID),
    FOREIGN KEY (Employee_ID) REFERENCES Employee(Employee_ID)
) ENGINE=InnoDB;

CREATE TABLE Rental_Item (
    Rental_Item_ID INT PRIMARY KEY,
    Rental_ID INT,
    Equipment_ID INT,
    Quantity INT NOT NULL,
    FOREIGN KEY (Rental_ID) REFERENCES Rental(Rental_ID),
    FOREIGN KEY (Equipment_ID) REFERENCES Equipment(Equipment_ID)
) ENGINE=InnoDB;

CREATE TABLE Payment (
    Payment_ID INT PRIMARY KEY,
    Rental_ID INT UNIQUE,
    Amount DECIMAL(10,2) NOT NULL,
    Payment_Method VARCHAR(30) NOT NULL,
    Payment_Date DATE NOT NULL,
    Payment_Status VARCHAR(20) NOT NULL,
    FOREIGN KEY (Rental_ID) REFERENCES Rental(Rental_ID)
) ENGINE=InnoDB;

CREATE TABLE Maintenance (
    Maintenance_ID INT PRIMARY KEY,
    Equipment_ID INT,
    Maintenance_Date DATE NOT NULL,
    Description VARCHAR(255) NOT NULL,
    Cost DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (Equipment_ID) REFERENCES Equipment(Equipment_ID)
) ENGINE=InnoDB;
