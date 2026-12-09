USE Equipment_Rental_Management;

-- PHASE 4: TRANSACTION COMMANDS
-- COMMIT: this change is saved permanently.
START TRANSACTION;
UPDATE Rental SET Return_Date = '2026-08-04' WHERE Rental_ID = 502;
COMMIT;

-- ROLLBACK: the uncommitted update is undone.
START TRANSACTION;
UPDATE Rental SET Due_Date = '2026-08-04' WHERE Rental_ID = 503;
ROLLBACK;

-- SAVEPOINT: demonstrate rollback to a point within a transaction.
START TRANSACTION;
UPDATE Rental SET Due_Date = '2026-08-09' WHERE Rental_ID = 503;
SAVEPOINT sp1;
UPDATE Rental SET Due_Date = '2026-08-10' WHERE Rental_ID = 503;
ROLLBACK TO sp1;
COMMIT;

-- DEMONSTRATE ATOMICITY: update then roll back.
START TRANSACTION;
UPDATE Payment SET Payment_Status = 'Paid' WHERE Payment_ID = 701;
ROLLBACK;
