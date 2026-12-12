import requests
import os
from dotenv import load_dotenv

load_dotenv()

RPC_URL = os.getenv("POCKET_RPC_URL")

payload = {
    "jsonrpc": "2.0",
    "method": "eth_blockNumber",
    "params": [],
    "id": 1
}

try:
    response = requests.post(
        RPC_URL,
        json=payload,
        timeout=15
    )

    print("HTTP Status:", response.status_code)
    print("Response:", response.json())

except requests.exceptions.RequestException as error:
    print("Connection failed:", error)