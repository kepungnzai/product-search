from sentence_transformers import SentenceTransformer
import psycopg2

print("done with model downloading")
# Example items
items = [
    ("beer battered fries", "food", "snack"),
    ("broccoli", "vegetable", "greens"),
    ("beer", "beverage", "alcohol")
]


print("connecting to db")
# Connect to Postgres
conn = psycopg2.connect("dbname=vector_demo user=postgres password=postgres host=localhost")
cur = conn.cursor()

print("set up extensions")

cur.execute("""
 CREATE EXTENSION IF NOT EXISTS vector;
""")

cur.execute("""
 CREATE EXTENSION IF NOT EXISTS pg_trgm;
""")


print("creating table")

# Create table with pgvector
cur.execute("""
CREATE TABLE IF NOT EXISTS items (
    id SERIAL PRIMARY KEY,
    name TEXT,
    category TEXT,
    subcategory TEXT,
    embedding vector(384)
);
""")

#print("populating table")
# Insert with concatenated context
# for name, cat, subcat in items:
#     text = f"{name} - {cat} - {subcat}"
#     emb = model.encode(text).tolist()
#     cur.execute("INSERT INTO items (name, category, subcategory, embedding) VALUES (%s, %s, %s, %s)",
#                 (name, cat, subcat, emb))

# conn.commit()
# Example search
