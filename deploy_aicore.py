import json
import sys
import yaml 
# Keeping the older import name that matched your 'dir(client)' output
from ai_core_sdk.ai_core_v2_client import AICoreV2Client 

# --- CONFIGURATION SECTION (MUST BE ACCURATE) ---

SERVICE_KEY_FILE = "service-key.json"
DEPLOYMENT_MANIFEST_FILE = "deployment.yaml"
AI_RESOURCE_GROUP = "Grounding"

# ⚠️ CRITICAL FIX: The working URL from your deployed Application Router
APP_ROUTER_ROUTE = "aicore-deploy-router-triumphant-hyrax-ql.cfapps.us10-001.hana.ondemand.com"

# The SDK's base URL must include the 'https://' and the '/aicore' proxy path
APP_ROUTER_URL = f"https://{APP_ROUTER_ROUTE}/aicore" 

# ---------------------------------------------------

def deploy_ai_core_resource():
    print("--- Starting SAP AI Core Deployment Script ---")
    
    # 1. Load Configuration Files
    try:
        with open(SERVICE_KEY_FILE, "r") as f:
            skey = json.load(f)
        print(f"✅ Loaded Service Key from {SERVICE_KEY_FILE}.")
        
        with open(DEPLOYMENT_MANIFEST_FILE, "r") as f:
            deployment_manifest = yaml.safe_load(f)
            
        print(f"✅ Loaded Deployment Manifest from {DEPLOYMENT_MANIFEST_FILE}.")
        print(f"   Resource Kind: {deployment_manifest.get('kind', 'Unknown')}")
            
    except Exception as e:
        print(f"❌ Error during file loading: {e}")
        sys.exit(1)


    # 2. Initialize the SDK Client
    try:
        print(f"\nAttempting to initialize client with Base URL: {APP_ROUTER_URL}")
        
        client = AICoreV2Client(
            base_url=APP_ROUTER_URL, 
            auth_url=skey["url"] + "/oauth/token",
            client_id=skey["clientid"],
            client_secret=skey["clientsecret"]
        )
        print("✅ SDK Client Initialized and Authenticated successfully.")
        
    except Exception as e:
        print(f"\n❌ Client Initialization Failed:")
        print(e)
        sys.exit(1)

    # 3. Create the Resource using the confirmed method name and positional arguments
    resource_kind = deployment_manifest.get("kind", "Unknown")
    
    if resource_kind == "Deployment":
        try:
            print(f"\nAttempting to create {resource_kind} in '{AI_RESOURCE_GROUP}' via client.deployment.create() using positional arguments...")
            
            # ⚠️ FINAL POSITIONAL FIX: Pass arguments in order without keywords
            new_resource = client.deployment.create(
                AI_RESOURCE_GROUP, # Position 1: resource_group
                deployment_manifest # Position 2: resource data
            )
            
            print(f"\n✨ SUCCESS: Deployment Created!")
            print(f"   Name: {new_resource.name}")
            print(f"   ID: {new_resource.id}")
            print("\nDeployment may take a few minutes to complete. Check the AI Launchpad.")
            
        except Exception as e:
            print(f"\n❌ Deployment Creation Failed (API Error):")
            # If this fails with a Python TypeError, the method signature is different.
            # If it passes, the server API will respond with an HTTP error or success.
            print(e)
            
    else:
        print(f"\n⚠️ WARNING: Expected 'kind: Deployment' but found '{resource_kind}'. Aborting creation.")


if __name__ == "__main__":
    deploy_ai_core_resource()
