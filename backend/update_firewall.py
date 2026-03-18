"""Update Cosmos DB firewall via Azure REST API (with DNS fix)."""
import dns_fix
dns_fix.check_and_apply()

from azure.identity import AzureCliCredential
import requests
import json

cred = AzureCliCredential()

# First, discover the correct subscription ID
token = cred.get_token("https://management.azure.com/.default")
headers = {"Authorization": f"Bearer {token.token}", "Content-Type": "application/json"}

subs_resp = requests.get(
    "https://management.azure.com/subscriptions?api-version=2022-12-01",
    headers=headers
)
subs = subs_resp.json().get("value", [])
sub_id = None
for s in subs:
    sid = s["subscriptionId"]
    name = s["displayName"]
    print(f"Found subscription: {sid} - {name}")
    sub_id = sid  # use the last one (or first)

if not sub_id:
    print("No subscriptions found!")
    exit(1)

# Use the first subscription
sub_id = subs[0]["subscriptionId"]
print(f"Using subscription: {sub_id}")
rg = "FUPWEBSITEDEMO"
account = "fup-demo-cosmos"

token = cred.get_token("https://management.azure.com/.default")
headers = {"Authorization": f"Bearer {token.token}", "Content-Type": "application/json"}
url = f"https://management.azure.com/subscriptions/{sub_id}/resourceGroups/{rg}/providers/Microsoft.DocumentDB/databaseAccounts/{account}?api-version=2024-05-15"

# GET current config
resp = requests.get(url, headers=headers)
if not resp.ok:
    print(f"GET failed: {resp.status_code}")
    print(resp.text[:500])
    exit(1)

data = resp.json()
current_rules = data.get("properties", {}).get("ipRules", [])
print(f"Current IP rules: {json.dumps(current_rules)}")

# Clear all IP rules (allow all public access)
data["properties"]["ipRules"] = []
print("Clearing all IP rules (allowing all public access)")

resp2 = requests.put(url, headers=headers, json=data)
print(f"Update status: {resp2.status_code}")
if not resp2.ok:
    print(resp2.text[:500])
else:
    print("Firewall updated successfully!")
