from sentence_transformers import SentenceTransformer
import psycopg2

print("setting up model")
# Pick a model (try MiniLM first)
model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')

print("connecting to db")
# Connect to Postgres
conn = psycopg2.connect("dbname=vector_demo user=postgres password=postgres host=localhost")
cur = conn.cursor()

cur.execute("""
 CREATE EXTENSION IF NOT EXISTS pg_trgm;
""")

print("running query against table")
query = "battered"
category = "food"
query_emb = model.encode(query).tolist()

print(f"keyword used for query:[{query}]")

cur.execute("""
SELECT id, name, category, subcategory,
       (1 - (embedding <=> %s::vector)) AS semantic_score,
       similarity(name, CAST(%s AS text)) AS keyword_score,
       (0.7 * (1 - (embedding <=> %s::vector)) +
        0.3 * similarity(name, CAST(%s AS text))) AS final_score
FROM items
WHERE category = %s
ORDER BY final_score DESC
LIMIT 5;
""", (query_emb, query, query_emb, query, category))

print("Search results for:", query)
for row in cur.fetchall():
    print(row)