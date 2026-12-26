import os
import json
import requests
import mysql.connector
from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel
import sqlglot
from sqlglot import exp
from fastapi import HTTPException

load_dotenv()      # .env file read krna
app = FastAPI()    # server banana (sirf ek baar)

def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
    )

def history_db(sql, values=()):
    conn = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("APP_DB_USER"),
        password=os.getenv("APP_DB_PASSWORD"),
        database="app_data",
        autocommit=True,
    )
    cursor = conn.cursor(dictionary=True)
    cursor.execute(sql, values)
    result = cursor.fetchall() if cursor.with_rows else cursor.lastrowid
    conn.close()
    return result

@app.get("/api/history")
def history():
    return history_db("SELECT * FROM query_history ORDER BY id DESC LIMIT 100")

@app.get("/api/health")
def health():
    return {"status": "ok"}

@app.get("/api/schema")
def schema():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT table_name, column_name, data_type
        FROM information_schema.columns
        WHERE table_schema = %s
        ORDER BY table_name, ordinal_position
    """, (os.getenv("DB_NAME"),))

    result = {}
    for table, column, dtype in cursor.fetchall():
        result.setdefault(table, []).append({"column": column, "type": dtype})

    conn.close()
    return result

class Question(BaseModel):   # the shape of the incoming data
    question: str

@app.post("/api/sql/generate")
def generate(q: Question):
    prompt = f"""You write MySQL queries.
Database schema: {json.dumps(schema())}
Write one SELECT query for this question: {q.question}
Reply in JSON with keys "sql" and "explanation"."""

    response = requests.post(
        os.getenv("OLLAMA_BASE_URL") + "/api/generate",
        json={
            "model": os.getenv("OLLAMA_MODEL"),
            "prompt": prompt,
            "format": "json",
            "stream": False,
            "options": {"num_gpu": 0},   # graphics card use mat karo
        },
        timeout=300,
    )
    if not response.ok:
        print("OLLAMA ERROR:", response.text)
    response.raise_for_status()
    data = json.loads(response.json()["response"])
    data["id"] = history_db(
        "INSERT INTO query_history (user_question, generated_sql, explanation, status) VALUES (%s, %s, %s, %s)",
        (q.question, str(data.get("sql")), str(data.get("explanation")), "generated"),
    )
    return data
class SqlRequest(BaseModel):
    sql: str

def validate(sql):
    try:
        statements = sqlglot.parse(sql.strip().rstrip(";"), read="mysql")
    except sqlglot.errors.SqlglotError:
        raise HTTPException(400, "SQL samajh nahi aaya")

    # sirf EK query, aur wo SELECT honi chahiye
    if len(statements) != 1 or not isinstance(statements[0], (exp.Select, exp.Union)):
        raise HTTPException(400, "Sirf ek SELECT query allowed hai")

    tree = statements[0]
    if tree.find(exp.Into) or tree.find(exp.Lock):
        raise HTTPException(400, "Ye query allowed nahi hai")

    # sirf apne database ki tables
    allowed = set(schema()) | {c.alias for c in tree.find_all(exp.CTE)}
    for table in tree.find_all(exp.Table):
        if table.name not in allowed or table.db not in ("", os.getenv("DB_NAME")):
            raise HTTPException(400, f"Table allowed nahi: {table.name}")

@app.post("/api/sql/execute")
def execute(req: SqlRequest):
    validate(req.sql)
    conn = get_connection()
    try:
        cursor = conn.cursor(buffered=True)
        cursor.execute("SET SESSION max_execution_time = 5000")  # 5 second limit
        cursor.execute(req.sql)
        columns = [c[0] for c in cursor.description]
        rows = cursor.fetchmany(500)   # zyada se zyada 500 rows
        return {"columns": columns, "rows": rows}
    except mysql.connector.Error as e:
        raise HTTPException(400, e.msg)
    finally:
        conn.close()