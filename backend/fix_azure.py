"""Fix Cosmos DB: enable local auth + clear firewall + get key."""
import dns_fix
dns_fix.check_and_apply()

from azure.identity import AzureCliCredential
import requests
import json

cred = AzureCliCredential()
token = cred.get_token("https://management.azure.com/.default")
headers = {"Authorization": f"Bearer {token.token}", "Content-Type": "application/json"}

# Discover subscription
subs = requests.get(
    "https://management.azure.com/subscriptions?api-version=2022-12-01",
    headers=headers
).json().get("value", [])
sub_id = subs[0]["subscriptionId"]
print(f"Subscription: {sub_id}")

rg = "FUPWEBSITEDEMO"
account = "fup-demo-cosmos"
base = f"https://management.azure.com/subscriptions/{sub_id}/resourceGroups/{rg}/providers/Microsoft.DocumentDB/databaseAccounts/{account}"

# 1. Get current config
resp = requests.get(f"{base}?api-version=2024-05-15", headers=headers)
data = resp.json()
props = data.get("properties", {})
print(f"publicNetworkAccess: {props.get('publicNetworkAccess')}")
print(f"disableLocalAuth: {props.get('disableLocalAuth')}")
print(f"ipRules: {json.dumps(props.get('ipRules', []))}")
print(f"isVirtualNetworkFilterEnabled: {props.get('isVirtualNetworkFilterEnabled')}")
print(f"virtualNetworkRules: {json.dumps(props.get('virtualNetworkRules', []))}")

# 2. Fix config: enable local auth, clear all IP rules, disable vnet filter
changes_needed = False
if props.get("disableLocalAuth"):
    data["properties"]["disableLocalAuth"] = False
    changes_needed = True
    print("\n>> Enabling local (key-based) auth")

if props.get("ipRules"):
    data["properties"]["ipRules"] = []
    changes_needed = True
    print(">> Clearing IP rules")

if props.get("isVirtualNetworkFilterEnabled"):
    data["properties"]["isVirtualNetworkFilterEnabled"] = False
    changes_needed = True
    print(">> Disabling VNet filter")

if props.get("publicNetworkAccess") != "Enabled":
    data["properties"]["publicNetworkAccess"] = "Enabled"
    changes_needed = True
    print(">> Enabling public network access")

if changes_needed:
    print("\nUpdating Cosmos DB account...")
    for attempt in range(5):
        resp2 = requests.put(f"{base}?api-version=2024-05-15", headers=headers, json=data)
        print(f"  Attempt {attempt+1}: status {resp2.status_code}")
        if resp2.ok:
            print("  Cosmos DB updated successfully!")
            break
        elif resp2.status_code == 412:
            print("  Lock still held, waiting 30s...")
            import time
            time.sleep(30)
        else:
            print(resp2.text[:500])
            break
else:
    print("\nNo changes needed")

# 3. Get the Cosmos DB key
print("\nFetching Cosmos DB keys...")
keys_resp = requests.post(f"{base}/listKeys?api-version=2024-05-15", headers=headers)
if keys_resp.ok:
    keys = keys_resp.json()
    primary_key = keys.get("primaryMasterKey", "")
    print(f"Primary key: {primary_key[:10]}...{primary_key[-5:]}")
    
    # Write it to .env
    import os
    env_path = os.path.join(os.path.dirname(__file__), ".env")
    with open(env_path, "r") as f:
        env_content = f.read()
    
    # Update COSMOS_KEY
    if "COSMOS_KEY=" in env_content:
        lines = env_content.split("\n")
        new_lines = []
        for line in lines:
            if line.startswith("COSMOS_KEY="):
                new_lines.append(f"COSMOS_KEY={primary_key}")
            else:
                new_lines.append(line)
        env_content = "\n".join(new_lines)
    else:
        env_content += f"\nCOSMOS_KEY={primary_key}\n"
    
    with open(env_path, "w") as f:
        f.write(env_content)
    print("Updated .env with COSMOS_KEY")
else:
    print(f"Failed to get keys: {keys_resp.status_code}")
    if "disableLocalAuth" in keys_resp.text:
        print("Local auth is still disabled — the update may take a few minutes to propagate")
    print(keys_resp.text[:300])

# 4. Also get OpenAI key
openai_account = "fup-demo-openai"
openai_base = f"https://management.azure.com/subscriptions/{sub_id}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/accounts/{openai_account}"

# Check if local auth is disabled on OpenAI
oai_resp = requests.get(f"{openai_base}?api-version=2023-05-01", headers=headers)
if oai_resp.ok:
    oai_data = oai_resp.json()
    oai_props = oai_data.get("properties", {})
    disable_local = oai_props.get("disableLocalAuth", False)
    print(f"\nOpenAI disableLocalAuth: {disable_local}")
    
    if disable_local:
        oai_data["properties"]["disableLocalAuth"] = False
        print(">> Enabling local auth on OpenAI...")
        resp3 = requests.put(f"{openai_base}?api-version=2023-05-01", headers=headers, json=oai_data)
        print(f"OpenAI update status: {resp3.status_code}")
    
    # Get OpenAI keys
    oai_keys_resp = requests.post(f"{openai_base}/listKeys?api-version=2023-05-01", headers=headers)
    if oai_keys_resp.ok:
        oai_keys = oai_keys_resp.json()
        oai_key = oai_keys.get("key1", "")
        print(f"OpenAI key: {oai_key[:10]}...{oai_key[-5:]}")
        
        # Update .env with OpenAI key
        with open(env_path, "r") as f:
            env_content = f.read()
        
        if "AZURE_OPENAI_KEY=" in env_content:
            lines = env_content.split("\n")
            new_lines = []
            for line in lines:
                if line.startswith("AZURE_OPENAI_KEY="):
                    new_lines.append(f"AZURE_OPENAI_KEY={oai_key}")
                else:
                    new_lines.append(line)
            env_content = "\n".join(new_lines)
        else:
            env_content += f"\nAZURE_OPENAI_KEY={oai_key}\n"
        
        with open(env_path, "w") as f:
            f.write(env_content)
        print("Updated .env with AZURE_OPENAI_KEY")
    else:
        print(f"OpenAI keys: {oai_keys_resp.status_code} (may need propagation)")

print("\nDone!")
