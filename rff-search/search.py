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
WITH pre_filtered_items AS (
    -- Step 1: Pre-filter the dataset using structured metadata
    -- This narrows the search to only relevant product categories.
    -- For "beer battered fries", this should be 'food' or 'snack'.
    -- We can use an OR clause for more general queries.
    SELECT id, name, description_tsv, embedding
    FROM items
    WHERE category = 'Food'
),
lexical_rank AS (
    -- Step 2: Perform a lexical search and assign a rank.
    -- The to_tsquery function handles stemming and stop words.
    -- We're getting the top 100 candidates based on keyword relevance.
    SELECT id, RANK() OVER (ORDER BY ts_rank(description_tsv, to_tsquery('english', 'beer & fries')) DESC) AS rank
    FROM pre_filtered_items
    WHERE description_tsv @@ to_tsquery('english', 'beer & fries')
    LIMIT 100
),
semantic_rank AS (
    -- Step 3: Perform a semantic search on the pre-filtered set and assign a rank.
    -- The <=> operator calculates cosine distance.
    -- We're getting the top 100 candidates based on semantic similarity.
    SELECT id, RANK() OVER (ORDER BY embedding <=> '[...query embedding...]' ASC) AS rank
    FROM pre_filtered_items
    ORDER BY embedding <=> '[...query embedding...]' ASC
    LIMIT 100
)
-- Step 4: Fuse the results using Reciprocal Rank Fusion (RRF).
-- The RRF formula is implemented in the final SELECT statement.
SELECT id, SUM(1.0 / (60 + rank)) AS rrf_score
FROM (
    SELECT id, rank FROM lexical_rank
    UNION ALL
    SELECT id, rank FROM semantic_rank
) AS combined_ranks
GROUP BY id
ORDER BY rrf_score DESC
LIMIT 5;
""", (query_emb, query, query_emb, query, category))

print("Search results for:", query)
for row in cur.fetchall():
    print(row)