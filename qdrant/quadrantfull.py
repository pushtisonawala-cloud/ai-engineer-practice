import json
import os
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    FieldCondition,
    Filter,
    MatchValue,
    PayloadSchemaType,
    PointStruct,
    VectorParams,
)
from sentence_transformers import SentenceTransformer

load_dotenv()

QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

COLLECTION_NAME = "knowledge_filter"
EMBEDDING_SIZE = 384

client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)
groq_client = Groq(api_key=GROQ_API_KEY)
model = SentenceTransformer("all-MiniLM-L6-v2")

with Path(__file__).with_name("knowledge.json").open(encoding="utf-8") as file:
    documents = json.load(file)

texts = [document["text"] for document in documents]
embeddings = model.encode(texts)

if not client.collection_exists(COLLECTION_NAME):
    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(
            size=EMBEDDING_SIZE,
            distance=Distance.COSINE,
        ),
    )

client.create_payload_index(
    collection_name=COLLECTION_NAME,
    field_name="category",
    field_schema=PayloadSchemaType.KEYWORD,
    wait=True,
)

points = [
    PointStruct(
        id=index,
        vector=embedding.tolist(),
        payload=document,
    )
    for index, (document, embedding) in enumerate(zip(documents, embeddings))
]
client.upsert(collection_name=COLLECTION_NAME, points=points)


def search_with_filter(query, query_filter=None, top_k=3):
    return client.query_points(
        collection_name=COLLECTION_NAME,
        query=model.encode(query).tolist(),
        limit=top_k,
        with_payload=True,
        query_filter=query_filter,
    ).points


def ask_llm(question, context):
    prompt = f"""Answer using only the information in the context.
If the answer is not present, say: "I don't know based on the provided information."

Context:
{context}

Question: {question}"""

    response = groq_client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": prompt}],
    )
    return response.choices[0].message.content


leave_filter = Filter(
    must=[
        FieldCondition(
            key="category",
            match=MatchValue(value="leave"),
        )
    ]
)
question = "How many vacation days do I get?"
results = search_with_filter(question, leave_filter)

print("\nSearch results:")
for result in results:
    print(f"Score: {result.score:.3f}")
    print(result.payload["text"])

context = "\n".join(result.payload["text"] for result in results)
answer = ask_llm(question, context)

print("\nFinal answer:")
print(answer)
client.close()
