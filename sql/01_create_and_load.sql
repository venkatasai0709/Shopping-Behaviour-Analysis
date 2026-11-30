-- =====================================================================
-- Customer Shopping Behaviour Analysis - MySQL setup
-- Option A: run python/customer_analysis.py with MYSQL_URL set (it creates
--           and fills the table for you) and skip this file.
-- Option B: create the table here and import the cleaned CSV.
-- =====================================================================

CREATE DATABASE IF NOT EXISTS customer_behavior;
USE customer_behavior;

DROP TABLE IF EXISTS customer;

CREATE TABLE customer (
    customer_id             INT PRIMARY KEY,
    age                     INT,
    gender                  VARCHAR(10),
    item_purchased          VARCHAR(50),
    category                VARCHAR(30),
    purchase_amount         DECIMAL(10,2),
    location                VARCHAR(50),
    size                    VARCHAR(5),
    color                   VARCHAR(30),
    season                  VARCHAR(10),
    review_rating           DECIMAL(3,1),
    subscription_status     VARCHAR(3),
    shipping_type           VARCHAR(30),
    discount_applied        VARCHAR(3),
    previous_purchases      INT,
    payment_method          VARCHAR(30),
    frequency_of_purchases  VARCHAR(20),
    age_group               VARCHAR(20),
    purchase_frequency_days INT,
    customer_segment        VARCHAR(20)
);

-- Change the path to where the file sits on your machine.
-- If you get error 3948/1290, enable local_infile:
--   SET GLOBAL local_infile = 1;   and connect with --local-infile=1
-- Or use MySQL Workbench > right-click table > Table Data Import Wizard.
LOAD DATA LOCAL INFILE 'C:/path/to/data/customer_shopping_cleaned.csv'
INTO TABLE customer
FIELDS TERMINATED BY ','
OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS;

-- Sanity checks
SELECT COUNT(*) AS total_rows FROM customer;              -- expect 3900
SELECT SUM(review_rating IS NULL) AS null_ratings FROM customer;  -- expect 0
