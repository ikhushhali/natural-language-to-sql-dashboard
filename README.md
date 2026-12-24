# Natural Language to SQL Dashboard

Ask questions about a sales database in plain English. The app uses AI to
write the SQL, checks that it is safe, and runs it.

## Tech stack
- Backend: Python, FastAPI
- Database: MySQL (used in place of PostgreSQL)
- AI: Ollama (qwen2.5-coder:7b)
- Frontend: React (in progress)

## Completed
- MySQL demo sales database
- API to read the database schema
- AI SQL generation with explanation
- SQL safety checks (SELECT only)
- Query execution with a read-only user

## Pending
- Query history
- React dashboard, tables and charts