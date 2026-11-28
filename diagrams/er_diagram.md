# The Crowd Hub - Entity Relationship Diagram

```mermaid
erDiagram
direction LR
    users ||--o{ orders : places
    venues ||--o{ events : hosts
    events ||--o{ ticket_types : offers
    orders ||--|{ order_items : contains
    ticket_types ||--o{ order_items : purchased_as
    orders ||--o| payments : has

    users {
        INT user_id PK
        VARCHAR first_name
        VARCHAR last_name
        VARCHAR email UK
        VARCHAR password_hash
        ENUM role
        TIMESTAMP created_at
    }

    venues {
        INT venue_id PK
        VARCHAR venue_name
        VARCHAR location
        INT capacity
    }

    events {
        INT event_id PK
        INT venue_id FK
        VARCHAR event_name
        ENUM category
        DATETIME event_date
    }

    ticket_types {
        INT ticket_type_id PK
        INT event_id FK
        VARCHAR ticket_name
        DECIMAL price
        INT total_quantity
        INT available_quantity
    }

    orders {
        INT order_id PK
        INT user_id FK
        DATETIME order_date
        DECIMAL total_amount
    }

    order_items {
        INT order_item_id PK
        INT order_id FK
        INT ticket_type_id FK
        INT quantity
        DECIMAL unit_price
    }

    payments {
        INT payment_id PK
        INT order_id FK, UK
        DECIMAL amount
        VARCHAR payment_method
        DATETIME payment_date
    }
```