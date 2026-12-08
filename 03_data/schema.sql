-- Digital Lending Onboarding: analytical data model (SQLite / ANSI-compatible)
-- Grain notes are given per table.

DROP TABLE IF EXISTS customers;
CREATE TABLE customers (              -- one row per customer
    customer_id        TEXT PRIMARY KEY,
    age                INTEGER,
    city_tier          TEXT,          -- Tier 1 / Tier 2 / Tier 3
    employment_type    TEXT,          -- Salaried / Self-employed
    monthly_income     INTEGER,       -- INR
    credit_score       INTEGER,       -- NULL = new to credit
    credit_score_band  TEXT
);

DROP TABLE IF EXISTS applications;
CREATE TABLE applications (           -- one row per loan application
    application_id        TEXT PRIMARY KEY,
    customer_id           TEXT REFERENCES customers(customer_id),
    created_ts            TEXT,
    channel               TEXT,       -- Mobile App / Web / Partner/DSA / Referral
    device                TEXT,
    product               TEXT,
    requested_amount      INTEGER,
    final_status          TEXT,       -- Disbursed / Abandoned / Rejected / Failed
    last_stage_completed  TEXT,
    last_stage_seq        INTEGER,    -- 1..9
    drop_stage            TEXT,       -- stage where the journey ended (NULL if disbursed)
    drop_reason           TEXT,
    approved_amount       INTEGER,
    disbursed_amount      INTEGER,
    disbursed_ts          TEXT,
    last_activity_ts      TEXT
);

DROP TABLE IF EXISTS application_stage_events;
CREATE TABLE application_stage_events (  -- one row per stage outcome per application
    event_id        INTEGER PRIMARY KEY,
    application_id  TEXT REFERENCES applications(application_id),
    stage_seq       INTEGER,
    stage_name      TEXT,
    event_ts        TEXT,
    stage_status    TEXT              -- Completed / Dropped / Rejected
);

DROP TABLE IF EXISTS kyc_attempts;
CREATE TABLE kyc_attempts (           -- one row per KYC attempt (max 3 per application)
    kyc_attempt_id  INTEGER PRIMARY KEY,
    application_id  TEXT REFERENCES applications(application_id),
    attempt_no      INTEGER,
    kyc_method      TEXT,             -- Aadhaar OTP eKYC / DigiLocker / Video KYC / Manual Document Upload
    attempt_ts      TEXT,
    result          TEXT,             -- Success / Failed
    failure_reason  TEXT,
    duration_mins   REAL
);

DROP TABLE IF EXISTS income_verification;
CREATE TABLE income_verification (    -- one row per application that reached income verification
    application_id  TEXT PRIMARY KEY REFERENCES applications(application_id),
    method          TEXT,             -- Account Aggregator / PDF Statement Upload / Net Banking Login
    attempts        INTEGER,
    result          TEXT,
    failure_reason  TEXT,
    verified_ts     TEXT
);

DROP TABLE IF EXISTS credit_decisions;
CREATE TABLE credit_decisions (       -- one row per application submitted for underwriting
    application_id    TEXT PRIMARY KEY REFERENCES applications(application_id),
    decision_path     TEXT,           -- Auto Decision / Manual Underwriting
    decision          TEXT,           -- Approved / Rejected / Withdrawn
    rejection_reason  TEXT,
    submitted_ts      TEXT,
    decision_ts       TEXT,
    tat_hours         REAL,
    requested_amount  INTEGER,
    offer_amount      INTEGER
);

DROP TABLE IF EXISTS emandate_setup;
CREATE TABLE emandate_setup (         -- one row per application that accepted an offer
    application_id  TEXT PRIMARY KEY REFERENCES applications(application_id),
    mandate_type    TEXT,             -- UPI Autopay / Net Banking eNACH / Debit Card eNACH
    attempts        INTEGER,
    result          TEXT,
    failure_reason  TEXT
);
