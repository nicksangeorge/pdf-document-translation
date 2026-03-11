import requests
import time
import sys
from azure.identity import DefaultAzureCredential

# Azure AI Translator - Batch Document Translation (async, supports PDF)
# Docs: https://learn.microsoft.com/azure/ai-services/translator/document-translation/overview
#
# PDFs require the batch (async) API because translation involves OCR and layout
# reconstruction. The synchronous API only supports XML-based formats (.docx, .pptx, etc.).

# Replace with your Translator / Azure AI Services endpoint
ENDPOINT = "https://<your-resource>.cognitiveservices.azure.com"
API_VERSION = "2024-05-01"

# Source and target are Azure Blob Storage container URLs with SAS tokens.
# The source container holds the PDFs to translate.
# The target container is where translated PDFs will be written.
# Generate SAS tokens with read+list on source, write+list on target.
SOURCE_URL = "https://<your-storage>.blob.core.windows.net/<source-container>?<SAS>"
TARGET_URL = "https://<your-storage>.blob.core.windows.net/<target-container>?<SAS>"

SOURCE_LANG = "en"
TARGET_LANG = "es"

# Authenticate via Entra ID (requires `az login` or managed identity)
credential = DefaultAzureCredential()
token = credential.get_token("https://cognitiveservices.azure.com/.default")

headers = {
    "Authorization": f"Bearer {token.token}",
    "Content-Type": "application/json",
}

body = {
    "inputs": [
        {
            "source": {
                "sourceUrl": SOURCE_URL,
                "language": SOURCE_LANG,
            },
            "targets": [
                {
                    "targetUrl": TARGET_URL,
                    "language": TARGET_LANG,
                }
            ],
        }
    ]
}

batch_url = f"{ENDPOINT}/translator/document/batches?api-version={API_VERSION}"
print(f"Submitting batch translation to: {batch_url}")
response = requests.post(batch_url, headers=headers, json=body)

print(f"Response status: {response.status_code}")

if response.status_code == 202:
    operation_url = response.headers.get("Operation-Location")
    print(f"Job accepted. Polling: {operation_url}")

    while True:
        time.sleep(5)
        status_resp = requests.get(operation_url, headers=headers)
        status_data = status_resp.json()
        job_status = status_data.get("status", "Unknown")
        summary = status_data.get("summary", {})
        print(
            f"  Status: {job_status} | "
            f"Success: {summary.get('success', 0)} | "
            f"InProgress: {summary.get('inProgress', 0)} | "
            f"Failed: {summary.get('failed', 0)}"
        )

        if job_status in ("Succeeded", "Failed", "Cancelled"):
            break

    print(f"\nFinal status: {job_status}")
    print(f"Total documents: {summary.get('total', 0)}")

    charged = summary.get("totalCharacterCharged", 0)
    if charged:
        cost = (charged / 1_000_000) * 15.0
        print(f"\n--- Cost ---")
        print(f"Characters charged: {charged:,}")
        print(f"Rate: $15 per million characters (S1 Document Translation)")
        print(f"Estimated cost: ${cost:.6f}")

    # List individual document results
    docs_url = f"{operation_url}/documents"
    docs_resp = requests.get(docs_url, headers=headers)
    if docs_resp.status_code == 200:
        docs = docs_resp.json().get("value", [])
        for doc in docs:
            print(f"\n  Document: {doc.get('path', 'N/A')}")
            print(f"  Status: {doc.get('status', 'N/A')}")
            print(f"  Characters charged: {doc.get('characterCharged', 'N/A')}")
            if doc.get("error"):
                print(f"  Error: {doc['error']}")
else:
    print("Error submitting job:")
    print(response.text)
