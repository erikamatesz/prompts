SELECT DISTINCT
  o.*,
  c.email,
  p.category_id,
  (SELECT COUNT(*) FROM order_items oi2 WHERE oi2.order_id = o.id AND oi2.quantity > 1) AS multi_qty_items,
  (SELECT SUM(oi3.quantity * oi3.unit_price) FROM order_items oi3 WHERE oi3.order_id = o.id) AS computed_total
FROM orders o
JOIN order_items oi ON oi.order_id = o.id
JOIN products p ON p.id = oi.product_id
LEFT JOIN customers c ON CAST(c.id AS CHAR) = CAST(o.customer_id AS CHAR)
WHERE (DATE(o.order_date) >= DATE('2023-01-01') OR o.status <> 'CANCELLED')
  AND LOWER(c.email) LIKE '%gmail.com'
  AND p.discontinued = 0
  AND o.id NOT IN (
    SELECT r.order_id FROM refunds r WHERE r.status IN ('PENDING','REJECTED')
  )
  AND EXISTS (
    SELECT 1 FROM order_items oi4
    WHERE oi4.order_id = o.id AND oi4.quantity * oi4.unit_price > 100
  )
GROUP BY o.id, c.email, p.category_id
ORDER BY RAND()
LIMIT 1000;
