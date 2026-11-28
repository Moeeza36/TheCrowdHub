USE crowd_hub;

DELIMITER //

CREATE PROCEDURE purchase_tickets(
    IN p_user_id INT,
    IN p_ticket_type_id INT,
    IN p_quantity INT,
    IN p_payment_method VARCHAR(50)
)
BEGIN
    DECLARE v_price DECIMAL(10,2);
    DECLARE v_available INT DEFAULT NULL;
    DECLARE v_total DECIMAL(10,2);
    DECLARE v_order_id INT;

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    SELECT price, available_quantity
    INTO v_price, v_available
    FROM ticket_types
    WHERE ticket_type_id = p_ticket_type_id
    FOR UPDATE;

    IF v_available IS NULL THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Ticket type not found';
    END IF;

    IF p_quantity IS NULL OR p_quantity <= 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Invalid ticket quantity';
    END IF;

    IF v_available < p_quantity THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Not enough tickets available';
    END IF;

    SET v_total = v_price * p_quantity;

    INSERT INTO orders (user_id, total_amount)
    VALUES (p_user_id, v_total);

    SET v_order_id = LAST_INSERT_ID();

    INSERT INTO order_items
        (order_id, ticket_type_id, quantity, unit_price)
    VALUES
        (v_order_id, p_ticket_type_id, p_quantity, v_price);

    UPDATE ticket_types
    SET available_quantity = available_quantity - p_quantity
    WHERE ticket_type_id = p_ticket_type_id;

    INSERT INTO payments
        (order_id, amount, payment_method)
    VALUES
        (v_order_id, v_total, p_payment_method);

    COMMIT;

    SELECT v_order_id AS order_id,
           p_quantity AS tickets_purchased,
           v_total AS total_payment,
           'Purchase successful' AS status;
END //

DELIMITER ;