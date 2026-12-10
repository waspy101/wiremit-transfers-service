-- Database schema for the transfers service

CREATE TABLE customers (
    id         SERIAL PRIMARY KEY,
    full_name  VARCHAR(100) NOT NULL,
    email      VARCHAR(150) NOT NULL UNIQUE,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Each recipient belongs to one customer
CREATE TABLE recipients (
    id          SERIAL PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id),
    full_name   VARCHAR(100) NOT NULL,
    phone       VARCHAR(30),
    created_at  TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE transfers (
    id           SERIAL PRIMARY KEY,
    customer_id  INTEGER NOT NULL REFERENCES customers(id),
    recipient_id INTEGER NOT NULL REFERENCES recipients(id),
    amount       NUMERIC(10,2) NOT NULL CHECK (amount BETWEEN 10 AND 1000),
    fee          NUMERIC(10,2) NOT NULL CHECK (fee >= 2),
    total        NUMERIC(10,2) NOT NULL,
    status       VARCHAR(10) NOT NULL DEFAULT 'PENDING'
                 CHECK (status IN ('PENDING', 'PAID', 'FAILED', 'CANCELLED')),
    created_at   TIMESTAMP NOT NULL DEFAULT NOW()
);

-- Speeds up "show me this customer's transfers"
CREATE INDEX idx_transfers_customer ON transfers(customer_id);
