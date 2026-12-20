def search_products(query: str, top_k: int = 5, category: str = None):
    """Search for products using semantic similarity"""

    # Embed the query
    query_embedding = embed_text(query)

    # Build filter if category specified
    filter_dict = {"category": category} if category else None

    # Search Pinecone
    results = index.query(
        vector=query_embedding,
        top_k=top_k,
        include_metadata=True,
        filter=filter_dict
    )

    return results.matches

# Search for products
results = search_products("something to keep my coffee hot during commute")

for match in results:
    print(f"Score: {match.score:.3f}")
    print(f"  Product: {match.metadata['name']}")
    print(f"  Price: ${match.metadata['price']}")
    print()
