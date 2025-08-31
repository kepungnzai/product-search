from sentence_transformers import SentenceTransformer
import psycopg2

print("setting up model")
# Pick a model (try MiniLM first)
model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')

print("connecting to db")
# Connect to Postgres
conn = psycopg2.connect("dbname=vector_demo user=postgres password=postgres host=localhost")
cur = conn.cursor()

print("running query against table")
query = "beer battered fries"
query_emb = model.encode(query).tolist()

print(f"keyword used for query:[{query}]")

cur.execute("""
SELECT name, category, subcategory
FROM items WHERE category = %s
ORDER BY embedding <-> %s::vector
LIMIT 3;
""", ("food", query_emb,))

print("Search results for:", query)
for row in cur.fetchall():
    print(row)