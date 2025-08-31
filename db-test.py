import psycopg2

with psycopg2.connect("dbname=vector_demo user=postgres password=postgres host=localhost") as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT version()")
        print(cur.fetchone())


# dbname = "mydb"

# with psycopg2.connect("dbname=postgres user=postgres password=postgres host=localhost") as conn:
#     conn.autocommit = True  # CREATE DATABASE cannot run inside a transaction
#     with conn.cursor() as cur:
#         cur.execute(f"SELECT 1 FROM pg_database WHERE datname='{dbname}'")
#         exists = cur.fetchone()
#         if not exists:
#             cur.execute(f"CREATE DATABASE {dbname}")
#             print(f"Database {dbname} created")
#         else:
#             print(f"Database {dbname} already exists")
