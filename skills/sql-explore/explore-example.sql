-- Example of the format only. A small public library, PostgreSQL.
-- Copy the style, not the chapters: your chapters follow what your data shows.

-- =====================================================================
-- The library loans: what does the data really say?
-- Database: PostgreSQL 18, database "library"
-- Run from the project folder: psql -d library -v ON_ERROR_STOP=1 -f sql/01-explore.sql
-- Findings are from the run on 2026-03-02.
-- =====================================================================

SET default_transaction_read_only = on;


-- =====================================================================
-- Chapter 1. Is one row really one loan?
-- =====================================================================
-- The library wants to know which branches lend the most books (Q1).
-- Counting loans only works if each loan appears once, so we start there.

-- 1.1 We ask: does any loan_id appear more than once?
-- Why: a repeated loan would be counted twice for its branch.
SELECT COUNT(*)                           AS total_rows,
       COUNT(DISTINCT loan_id)            AS distinct_loans,
       COUNT(*) - COUNT(DISTINCT loan_id) AS extra_rows
FROM raw_loans;
-- We found: 8,412 rows but 8,300 loans, so 112 rows are extra.
-- Next: are they exact copies, or different versions of the same loan?

-- 1.2 We ask: are the repeated rows identical in every column?
-- Why: exact copies are safe to drop. Different versions need a decision.
SELECT COUNT(*) AS repeated_loans_with_differences
FROM (
    SELECT loan_id
    FROM (SELECT DISTINCT * FROM raw_loans) AS different_rows
    GROUP BY loan_id
    HAVING COUNT(*) > 1
) AS versions;
-- We found: 0. Every extra row is an exact copy.
-- Effect: Q1 is too high by 112 loans (1.3%) until the copies are removed.
-- Next: one loan is now one row. Does every loan belong to a known branch?


-- =====================================================================
-- Chapter 2. Loans from a branch that does not exist
-- =====================================================================
-- (the story continues)
