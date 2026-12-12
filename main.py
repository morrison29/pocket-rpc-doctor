import os
from dotenv import load_dotenv
from diagnostics import diagnose_rpc

load_dotenv()

rpc_url = os.getenv("POCKET_RPC_URL")

if not rpc_url:
    print("RPC endpoint not configured.")
else:
    report = diagnose_rpc(rpc_url)

    print("\n========== DIAGNOSTIC REPORT ==========")

    for key, value in report.items():
        print(f"{key}: {value}")

    print("=======================================")