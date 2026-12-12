-- Devices that were used by more than one customer.
-- Device ids are upper-cased and trimmed first so formatting cannot hide a match.
SELECT
    UPPER(TRIM(device_id))          AS device,
    COUNT(DISTINCT customer)        AS n_customers,
    GROUP_CONCAT(DISTINCT customer) AS customers,
    COUNT(*)                        AS n_transactions,
    GROUP_CONCAT(transaction_id)    AS transaction_ids
FROM (SELECT * FROM transactions ORDER BY transaction_id)
GROUP BY UPPER(TRIM(device_id))
HAVING COUNT(DISTINCT customer) > 1
ORDER BY n_customers DESC, n_transactions DESC;
