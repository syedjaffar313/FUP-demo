"""Retry Cosmos DB update until the lock clears."""
import dns_fix
dns_fix.check_and_apply()

from azure.identity import AzureCliCredential
import requests
import time

cred = AzureCliCredential()
token = cred.get_token("https://management.azure.com/.default")
headers = {"Authorization": f"Bearer {token.token}", "Content-Type": "application/json"}

sub = "254dce23-df48-41e0-9f27-2e77e2c51ca8"
base = f"https://management.azure.com/subscriptions/{sub}/resourceGroups/FUPWEBSITEDEMO/providers/Microsoft.DocumentDB/databaseAccounts/fup-demo-cosmos"

for attempt in range(20):
    print(f"\n--- Attempt {attempt+1} ---")
    # Fresh GET each time (in case the lock was from modifying stale data)
    r = requests.get(f"{base}?api-version=2024-05-15", headers=headers)
    d = r.json()
    p = d["properties"]
    print(f"  public={p['publicNetworkAccess']}  localAuth={p['disableLocalAuth']}  ipRules={len(p.get('ipRules',[]))}")
    
    needs_update = (
        p.get("disableLocalAuth") or
        p.get("publicNetworkAccess") != "Enabled" or
        len(p.get("ipRules", [])) > 0
    )
    
    if not needs_update:
        print("  ALL GOOD - no update needed!")
        break
    
    p["disableLocalAuth"] = False
    p["publicNetworkAccess"] = "Enabled"
    p["ipRules"] = []
    
    r2 = requests.put(f"{base}?api-version=2024-05-15", headers=headers, json=d)
    print(f"  PUT status: {r2.status_code}")
    
    if r2.ok:
        print("  SUCCESS!")
        break
    elif r2.status_code == 412:
        print("  Still locked, waiting 30s...")
        time.sleep(30)
    else:
        print(f"  Error: {r2.text[:200]}")
        break

print("\nDone")
