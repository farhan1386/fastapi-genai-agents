import weaviate
from weaviate.classes.init import Auth

# Connect to Weaviate Cloud
client = weaviate.connect_to_weaviate_cloud(
    cluster_url="your-cluster-url",
    auth_credentials=Auth.api_key("your-api-key"),
    headers={"X-OpenAI-Api-Key": "your-openai-key"}
)

# Define schema for products
client.collections.create(
    name="Product",
    vectorizer_config=weaviate.classes.config.Configure.Vectorizer.text2vec_openai(),
    properties=[
        weaviate.classes.config.Property(
            name="name",
            data_type=weaviate.classes.config.DataType.TEXT
        ),
        weaviate.classes.config.Property(
            name="description",
            data_type=weaviate.classes.config.DataType.TEXT
        ),
        weaviate.classes.config.Property(
            name="category",
            data_type=weaviate.classes.config.DataType.TEXT
        ),
        weaviate.classes.config.Property(
            name="price",
            data_type=weaviate.classes.config.DataType.NUMBER
        )
    ]
)

# Add products
products = client.collections.get("Product")
products.data.insert({
    "name": "Yeti Rambler 20oz",
    "description": "Stainless steel vacuum insulated tumbler",
    "category": "drinkware",
    "price": 35.00
})

# Search with hybrid (vector + keyword)
response = products.query.hybrid(
    query="insulated coffee tumbler",
    limit=5
)
