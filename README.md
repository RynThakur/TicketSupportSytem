# Support Ticket System (LLM-Powered)

A full-stack Support Ticket System built using **Django + Django REST Framework + PostgreSQL + React**, containerized using **Docker + Docker Compose**.

Users can submit support tickets, browse/filter/search them, update their status, and view aggregated statistics.  
When a ticket description is entered, the system calls an **LLM API** to automatically suggest the **category** and **priority**, which the user can override before submission.

---

## Features

### Ticket Management
- Create support tickets (title + description required)
- LLM-based auto-suggestion of:
  - Category: `billing`, `technical`, `account`, `general`
  - Priority: `low`, `medium`, `high`, `critical`
- User can override suggested values before submitting
- Ticket status workflow:
  - `open` → `in_progress` → `resolved` → `closed`

### Ticket Listing
- List all tickets (newest first)
- Filter by:
  - category
  - priority
  - status
- Search by title + description

### Stats Dashboard
Aggregated ticket statistics using **database-level ORM aggregation** (no Python loops for counting):
- total tickets
- open tickets
- average tickets per day
- priority breakdown
- category breakdown

### Dockerized Setup
Entire project runs with:

```bash
docker compose up --build
Tech Stack
Backend
Django
Django REST Framework
PostgreSQL (Aiven Cloud supported)
django-filter
OpenAI API integration for LLM classification
Frontend
React
Axios
Infrastructure
Docker
Docker Compose
API Endpoints
Tickets
Method	Endpoint	Description
POST	/api/tickets/	Create a new ticket
GET	/api/tickets/	List tickets (newest first) with filters/search
PATCH	/api/tickets/<id>/	Update ticket status / override category & priority
LLM Classification
Method	Endpoint	Description
POST	/api/tickets/classify/	Suggest category + priority based on description
Stats
Method	Endpoint	Description
GET	/api/tickets/stats/	Returns aggregated ticket statistics
Filtering & Search Support
GET /api/tickets/ supports:
?category=billing
?priority=high
?status=open
?search=payment
Filters can be combined:
GET /api/tickets/?category=technical&priority=high&status=open&search=error
Stats Response Format
Example:
{
  "total_tickets": 124,
  "open_tickets": 67,
  "avg_tickets_per_day": 8.3,
  "priority_breakdown": {
    "low": 30,
    "medium": 52,
    "high": 31,
    "critical": 11
  },
  "category_breakdown": {
    "billing": 28,
    "technical": 55,
    "account": 22,
    "general": 19
  }
}
LLM Integration
How it works
Frontend calls /api/tickets/classify/ with the ticket description
Backend sends prompt to the LLM (OpenAI)
Returns suggestions:
{
  "suggested_category": "billing",
  "suggested_priority": "high"
}
Graceful Failure Handling
If the LLM fails/unreachable/returns invalid output, the API returns:
{
  "suggested_category": null,
  "suggested_priority": null
}
Ticket submission still works without suggestions.
Running the Project with Docker
1. Clone Repository
git clone <your-repo-url>
cd <repo-folder>
2. Create .env file in root directory
Create a .env file in the root directory (same level as docker-compose.yml):
POSTGRES_DB=your_db_name
POSTGRES_USER=your_db_user
POSTGRES_PASSWORD=your_db_password
POSTGRES_HOST=your_aiven_host.aivencloud.com
POSTGRES_PORT=your_port

OPENAI_API_KEY=your_openai_key_here
If you do not provide OPENAI_API_KEY, the app will still work but without LLM suggestions.
3. Start Application
docker compose up --build
Application URLs
Frontend: http://localhost:3000
Backend API: http://localhost:8000/api/tickets/
Notes
Database constraints are enforced via Django model fields and migrations.
Stats endpoint uses Django ORM aggregation (annotate, Count, TruncDate) as required.
Backend runs migrations automatically on container startup.
Filters/search are implemented using DRF + django-filter.
Future Improvements
Authentication (JWT)
Pagination for tickets
Better UI styling
Caching for stats endpoint
Rate limiting for classify endpoint
