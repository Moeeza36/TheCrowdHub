USE crowd_hub;

SELECT e.event_id, e.event_name, e.category,
       e.event_date, v.venue_name
FROM events e
JOIN venues v ON e.venue_id = v.venue_id
WHERE v.venue_id = 2;


SELECT u.first_name, u.last_name, e.event_name,
       t.ticket_name, oi.quantity, oi.unit_price
FROM users u
JOIN orders o ON u.user_id = o.user_id
JOIN order_items oi ON o.order_id = oi.order_id
JOIN ticket_types t ON oi.ticket_type_id = t.ticket_type_id
JOIN events e ON t.event_id = e.event_id
WHERE u.user_id = 1;


SELECT e.event_name,
       COALESCE(SUM(oi.quantity), 0) AS tickets_sold
FROM events e
LEFT JOIN ticket_types t ON e.event_id = t.event_id
LEFT JOIN order_items oi ON t.ticket_type_id = oi.ticket_type_id
GROUP BY e.event_id, e.event_name
ORDER BY tickets_sold DESC;


SELECT e.event_name, t.ticket_name,
       t.total_quantity, t.available_quantity
FROM events e
JOIN ticket_types t ON e.event_id = t.event_id
WHERE e.event_id = 101;


SELECT e.event_name,
       COALESCE(SUM(oi.quantity * oi.unit_price), 0) AS total_revenue
FROM events e
LEFT JOIN ticket_types t ON e.event_id = t.event_id
LEFT JOIN order_items oi ON t.ticket_type_id = oi.ticket_type_id
GROUP BY e.event_id, e.event_name
ORDER BY total_revenue DESC;


SELECT u.user_id, u.first_name, u.last_name,
       SUM(oi.quantity) AS tickets_purchased
FROM users u
JOIN orders o ON u.user_id = o.user_id
JOIN order_items oi ON o.order_id = oi.order_id
WHERE u.role = 'customer'
GROUP BY u.user_id, u.first_name, u.last_name
ORDER BY tickets_purchased DESC;


SELECT e.event_name,
       SUM(oi.quantity * oi.unit_price) AS total_sales
FROM events e
JOIN ticket_types t ON e.event_id = t.event_id
JOIN order_items oi ON t.ticket_type_id = oi.ticket_type_id
GROUP BY e.event_id, e.event_name
HAVING SUM(oi.quantity * oi.unit_price) > 100
ORDER BY total_sales DESC;


SELECT DATE_FORMAT(payment_date, '%Y-%m') AS revenue_month,
       SUM(amount) AS monthly_revenue
FROM payments
GROUP BY DATE_FORMAT(payment_date, '%Y-%m')
ORDER BY revenue_month;