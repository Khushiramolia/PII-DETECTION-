-- ============================================================
--  PII TEST DATASET — customers.sql
--  Contains: emails, phones, aadhaar, PAN, credit cards,
--            bank accounts, IFSC, GSTIN, IP addresses
-- ============================================================

CREATE DATABASE IF NOT EXISTS customers_db;
USE customers_db;

CREATE TABLE customers (
    id            INT PRIMARY KEY AUTO_INCREMENT,
    full_name     VARCHAR(100)  NOT NULL,
    email         VARCHAR(150)  UNIQUE NOT NULL,
    phone         VARCHAR(20),
    aadhaar       VARCHAR(14),
    pan           VARCHAR(10),
    date_of_birth DATE,
    address       TEXT,
    city          VARCHAR(60),
    state         VARCHAR(60),
    pincode       CHAR(6),
    gstin         VARCHAR(15),
    bank_account  VARCHAR(20),
    ifsc_code     VARCHAR(11),
    credit_card   VARCHAR(20),
    ip_address    VARCHAR(45),
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO customers
  (full_name, email, phone, aadhaar, pan, date_of_birth, address, city, state, pincode, gstin, bank_account, ifsc_code, credit_card, ip_address)
VALUES
  ('Aarav Mehta',   'aarav.mehta@gmail.com',     '+91 9876543210', '4821 7391 6625', 'ABCDE1234F', '1990-08-15', '42, Patel Nagar, Near Railway Station', 'Ahmedabad', 'Gujarat',       '380001', '24AAPFU0939F1ZV', '123456789012',   'SBIN0001234', '4111111111111234', '192.168.1.101'),
  ('Priya Sharma',  'priya.sharma@hospital.in',   '8765432109',    '1234 5678 9012', 'XYZAB5678C', '1985-03-22', '15, MG Road, 2nd Floor',               'Bangalore', 'Karnataka',     '560001', '29AABCU9603R1ZX', '987654321098',   'HDFC0002345', '5500005555555559', '10.0.0.55'),
  ('Rohan Verma',   'rohan.verma@company.com',    '7654321098',    '9876 5432 1098', 'PQRST9012U', '1992-11-10', '7, Lajpat Nagar Block C',              'Delhi',     'Delhi',         '110024', '07AAACR5055K1ZA', '456789012345',   'ICIC0003456', '4012888888881881', '172.16.0.10'),
  ('Kavya Nair',    'kavya.nair@example.com',     '9988776655',    '5555 7391 8821', 'DEFGH6789I', '1995-06-30', '23, Anna Salai, Ground Floor',         'Chennai',   'Tamil Nadu',    '600002', '33AAACS6582D1ZN', '789012345678',   'AXIS0004567', '4222222222222',   '192.0.2.50'),
  ('Arjun Patel',   'arjun.patel@startup.io',     '8877665544',    '3333 2222 1111', 'MNOPQ3456R', '1988-01-25', '9, Koregaon Park, Apt 4B',             'Pune',      'Maharashtra',   '411001', '27AAPFU0939F1ZV', '234567890123',   'KOTAK0005678', '378282246310005', '203.0.113.1'),
  ('Sneha Iyer',    'sneha.iyer@personal.com',    '9123456780',    '7890 1234 5678', 'STUVW7890X', '1993-07-14', '5, Besant Nagar, Lane 2',              'Chennai',   'Tamil Nadu',    '600090', '33AAGCS4699D1ZU', '345678901234',   'HDFC0006789', '4111111111111234', '198.51.100.5'),
  ('Vikram Gupta',  'vikram.g@personal.net',      '+91-9234567801','8901 2345 6789', 'YZABC8901D', '1991-09-03', 'Flat 4B, Vasant Kunj Phase II',        'Delhi',     'Delhi',         '110070', '07AAAFG4721R1ZM', '456789012345',   'ICIC0007890', '5425233430109903', '10.10.10.10'),
  ('Ananya Das',    'ananya.das@gmail.com',       '9345678912',    '9012 3456 7890', 'EFGHI2345J', '1994-12-19', '12, Salt Lake, Sector V',              'Kolkata',   'West Bengal',   '700091', '19AAAHD8349B1ZK', '567890123456',   'SBIN0008901', '4012888888881881', '172.31.0.1'),
  ('Rahul Singh',   'rahul.singh@rediffmail.com', '9456789023',    '6789 0123 4567', 'HIJKL6789M', '1987-04-11', '101, Civil Lines, Opp. Park',          'Allahabad', 'Uttar Pradesh', '211001', '09AAAGR1234B1ZC', '678901234567',   'PUNB0009012', '5500005555555559', '192.168.100.5'),
  ('Meera Reddy',   'meera.reddy@outlook.com',    '9567890134',    '2345 6789 0123', 'NOPQR2345S', '1996-08-27', '88, Jubilee Hills Road No. 10',       'Hyderabad', 'Telangana',     '500033', '36AAAFM9832K1ZL', '789012345678',   'ANDB0010123', '4111111111111234', '203.0.113.50');

-- Employee records with emergency contacts
CREATE TABLE employees (
    emp_id       VARCHAR(10) PRIMARY KEY,
    name         VARCHAR(100),
    work_email   VARCHAR(150),
    personal_email VARCHAR(150),
    mobile       VARCHAR(15),
    aadhaar      VARCHAR(14),
    pan          VARCHAR(10),
    passport     VARCHAR(10),
    vehicle_no   VARCHAR(12),
    emergency_name VARCHAR(100),
    emergency_phone VARCHAR(15),
    ip_address   VARCHAR(45)
);

INSERT INTO employees VALUES
('EMP001', 'Sneha Iyer',   'sneha@corp.com',   'sneha.iyer@personal.com',  '9123456780', '7890 1234 5678', 'STUVW7890X', 'A1234567', 'TN07GH3456', 'Ramesh Iyer',  '9876500001', '192.168.1.10'),
('EMP002', 'Vikram Gupta', 'vikram@corp.com',  'vikram.g@personal.net',    '9234567801', '8901 2345 6789', 'YZABC8901D', 'B9876543', 'DL01KL2345', 'Sunita Gupta', '9876500002', '192.168.1.11'),
('EMP003', 'Ananya Das',   'ananya@corp.com',  'ananya.das@gmail.com',     '9345678912', '9012 3456 7890', 'EFGHI2345J', 'C5555555', 'WB02MN6789', 'Tapas Das',   '9876500003', '192.168.1.12');
