# System Design and Architecture

Diagrams are written in Mermaid so they render directly on GitHub.

## 1. Use-case view

```mermaid
flowchart LR
    U[IT support staff / student] --> UC1[View dashboard]
    U --> UC2[Create a ticket]
    U --> UC3[Search and filter tickets]
    U --> UC4[Edit or delete a ticket]
    U --> UC5[View analytics]
    UC1 --> API[Flask REST API]
    UC2 --> API
    UC3 --> API
    UC4 --> API
    UC5 --> API
    API --> DB[(SQLite helpdesk.db)]
```

## 2. Class / module view

```mermaid
classDiagram
    class StreamlitApp {
        +load_data()
        +api_request()
        +goto()
        +dashboard()
        +tickets_view()
        +analytics_view()
        +create_view()
    }
    class FlaskAPI {
        +health()
        +list_tickets()
        +add_ticket()
        +edit_ticket()
        +remove_ticket()
        +stats_*( )
    }
    class DatabaseModule {
        +init_db()
        +validate_ticket()
        +fetch_all_tickets()
        +insert_ticket()
        +update_ticket()
        +delete_ticket()
        +get_*_stats()
    }
    class Ticket {
        +int ticket_id
        +str raised_by
        +str issue_type
        +str raised_date
        +str status
    }
    StreamlitApp --> FlaskAPI : HTTP JSON
    FlaskAPI --> DatabaseModule : function calls
    DatabaseModule --> Ticket : SQLite table "tickets"
```

## 3. Sequence — creating a ticket

```mermaid
sequenceDiagram
    participant User
    participant Streamlit
    participant API
    participant SQLite
    User->>Streamlit: Fill Raised By / Issue / Date / Status
    Streamlit->>Streamlit: Client-side validation
    Streamlit->>API: POST /tickets (JSON)
    API->>API: validate_ticket()
    API->>SQLite: INSERT with parameterized SQL
    SQLite-->>API: new ticket_id
    API-->>Streamlit: 201 + ticket JSON
    Streamlit-->>User: Success banner + refreshed counts
```

## 4. Entity–relationship view

The assignment fixes a single table, so there is one entity and no relationships.

```mermaid
erDiagram
    tickets {
        INTEGER ticket_id PK "auto-increment"
        TEXT raised_by "required"
        TEXT issue_type "required"
        TEXT raised_date "ISO date"
        TEXT status "Open / Assigned / Closed"
    }
```

Non-structural indexes are defined on `status`, `issue_type` and `raised_date`.

## 5. Deployment view

```mermaid
flowchart TD
    B[Browser] -->|HTTP| S[Streamlit frontend - app.py]
    S -->|HTTP localhost:5000| A[Flask REST API - api.py]
    A --> D[(helpdesk.db)]
    S -.->|starts once if needed| A
```

`app.py` starts the Flask server in a background thread on first load if it is
not already running, so `streamlit run app.py` is the only command needed.
