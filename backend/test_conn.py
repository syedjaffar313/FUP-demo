"""Quick test: Cosmos DB connection with DNS fix."""
import dns_fix
dns_fix.check_and_apply()

from azure.identity import AzureCliCredential
from azure.cosmos import CosmosClient

cred = AzureCliCredential()
client = CosmosClient("https://fup-demo-cosmos.documents.azure.com:443/", credential=cred)
db = client.get_database_client("fup_db")
container = db.get_container_client("prompts")
items = list(container.query_items("SELECT TOP 3 c.id, c.question FROM c", enable_cross_partition_query=True))
print(f"Got {len(items)} items")
for item in items:
    print(f"  {item['id']} - {item['question'][:50]}")
