SET NAMES utf8mb4;
USE crowd_hub;

INSERT INTO venues
    (venue_id, venue_name, location, capacity)
VALUES
    (1, 'Empire Polo Club', 'Indio, California', 125000),
    (2, 'Los Angeles Convention Center', 'Los Angeles, California', 100000),
    (3, 'Pokeathlon Dome', 'Johto Region', 5000),
    (4, 'CSUN University Student Union', 'Northridge, California', 3000),
    (5, 'CSUN Career Center', 'Northridge, California', 100),
    (6, 'Mount Fugu Village', 'Fictional Japanese Island', 500);

INSERT INTO events
    (event_id, venue_id, event_name, category, event_date)
VALUES
    (101, 1, 'Coachella', 'Concert', '2027-04-09 12:00:00'),
    (102, 2, 'Anime Expo', 'Conference', '2027-07-01 09:00:00'),
    (103, 3, 'Pokéathlon', 'Sporting', '2027-03-20 10:00:00'),
    (104, 4, 'Matador''s Nights', 'University', '2027-02-19 18:00:00'),
    (105, 5, 'Workshop 6: CV and Resume Basics', 'Workshop', '2027-02-10 13:00:00'),
    (106, 6, 'Night Market', 'Community', '2027-03-06 17:00:00');

INSERT INTO ticket_types
    (ticket_type_id, event_id, ticket_name, price,
     total_quantity, available_quantity)
VALUES
    (1, 101, 'General Admission', 499.00, 1000, 1000),
    (2, 101, 'VIP', 999.00, 200, 200),
    (3, 102, 'Single-Day Pass', 75.00, 500, 500),
    (4, 102, 'Four-Day Pass', 150.00, 300, 300),
    (5, 103, 'Spectator Pass', 15.00, 200, 200),
    (6, 103, 'Competitor Pass', 30.00, 100, 100),
    (7, 104, 'Student Admission', 0.00, 500, 500),
    (8, 104, 'Guest Admission', 10.00, 100, 100),
    (9, 105, 'Student Registration', 0.00, 50, 50),
    (10, 106, 'General Admission', 5.00, 200, 200),
    (11, 106, 'Activity Pass', 15.00, 100, 100);

INSERT INTO users
    (user_id, first_name, last_name, email, password_hash, role)
VALUES
    (1, 'Sophie', 'Park', 'sophie@example.com', 'disabled', 'customer'),
    (2, 'Daniel', 'Reyes', 'daniel@example.com', 'disabled', 'customer'),
    (3, 'Hana', 'Mori', 'hana@example.com', 'disabled', 'customer'),
    (4, 'Adam', 'Khan', 'adam@example.com', 'disabled', 'customer'),
    (5, 'Luna', 'Rivera', 'luna@example.com', 'disabled', 'customer'),
    (6, 'Alex', 'Chen', 'alex@example.com', 'disabled', 'admin');

INSERT INTO orders
    (order_id, user_id, order_date, total_amount)
VALUES
    (1, 1, '2026-11-01 10:30:00', 998.00),
    (2, 2, '2026-11-03 12:15:00', 150.00),
    (3, 3, '2026-11-05 14:00:00', 60.00),
    (4, 4, '2026-11-07 09:20:00', 0.00),
    (5, 5, '2026-11-10 16:45:00', 0.00),
    (6, 1, '2026-11-12 11:30:00', 45.00),
    (7, 2, '2026-10-15 13:00:00', 999.00),
    (8, 3, '2026-10-20 15:30:00', 225.00),
    (9, 5, '2026-10-25 17:00:00', 20.00),
    (10, 4, '2026-10-28 10:00:00', 60.00);

INSERT INTO order_items
    (order_item_id, order_id, ticket_type_id, quantity, unit_price)
VALUES
    (1, 1, 1, 2, 499.00),
    (2, 2, 4, 1, 150.00),
    (3, 3, 6, 2, 30.00),
    (4, 4, 7, 2, 0.00),
    (5, 5, 9, 1, 0.00),
    (6, 6, 11, 3, 15.00),
    (7, 7, 2, 1, 999.00),
    (8, 8, 3, 1, 75.00),
    (9, 8, 4, 1, 150.00),
    (10, 9, 8, 2, 10.00),
    (11, 10, 5, 4, 15.00);

INSERT INTO payments
    (payment_id, order_id, amount, payment_method, payment_date)
VALUES
    (1, 1, 998.00, 'Credit Card', '2026-11-01 10:30:00'),
    (2, 2, 150.00, 'Debit Card', '2026-11-03 12:15:00'),
    (3, 3, 60.00, 'Credit Card', '2026-11-05 14:00:00'),
    (4, 4, 0.00, 'Free Registration', '2026-11-07 09:20:00'),
    (5, 5, 0.00, 'Free Registration', '2026-11-10 16:45:00'),
    (6, 6, 45.00, 'Debit Card', '2026-11-12 11:30:00'),
    (7, 7, 999.00, 'Credit Card', '2026-10-15 13:00:00'),
    (8, 8, 225.00, 'Credit Card', '2026-10-20 15:30:00'),
    (9, 9, 20.00, 'Debit Card', '2026-10-25 17:00:00'),
    (10, 10, 60.00, 'Debit Card', '2026-10-28 10:00:00');

UPDATE ticket_types AS t
LEFT JOIN (
    SELECT ticket_type_id, SUM(quantity) AS sold
    FROM order_items
    GROUP BY ticket_type_id
) AS sales
ON t.ticket_type_id = sales.ticket_type_id
SET t.available_quantity =
    t.total_quantity - COALESCE(sales.sold, 0);