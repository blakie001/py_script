from psycopg2 import pool

db_url = "postgres://py_script:myPassword@localhost:5432/py_script"

db_pool = pool.ThreadedConnectionPool(minconn=1, maxconn=5, dsn=db_url)

def connectDB():
    try:
        conn = db_pool.getconn()
        print("DB Connected")
        return conn
    except Exception as error:
        print("DB Connection Error:", error)
        return None
