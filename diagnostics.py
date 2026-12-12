import requests
import time


def diagnose_rpc(rpc_url):

    print("\nStarting Pocket RPC Diagnostics...\n")

    payload = {
        "jsonrpc": "2.0",
        "method": "eth_blockNumber",
        "params": [],
        "id": 1
    }

    results = {
    "success": False,
    "http_success": None,
    "json_valid": None,
    "json_rpc_valid": None
    }

    try:
        start_time = time.perf_counter()

        response = requests.post(
            rpc_url,
            json=payload,
            timeout=15
        )

        end_time = time.perf_counter()

        response_time = round(
            (end_time - start_time) * 1000, 2
        )

        results["response_time"] = response_time
        results["http_status"] = response.status_code
        results["http_success"] = response.ok

        print(f"Response Time: {response_time} ms")
        print(f"HTTP Status: {response.status_code}")

        # Stop processing unsuccessful HTTP responses
        if not response.ok:
            results["http_success"] = False
            results["json_valid"] = None
            results["json_rpc_valid"] = None

            results["error"] = (
                f"HTTP error: {response.status_code}"
            )

            print("HTTP Validation: FAILED")
            print("JSON Validation: NOT TESTED")
            print("JSON-RPC Validation: NOT TESTED")
            print(results["error"])

            return results

        try:
            data = response.json()

        except ValueError:
            results["json_valid"] = False
            results["error"] = "Invalid JSON response."

            print("JSON Validation: FAILED")
            return results

        results["json_valid"] = True
        print("JSON Validation: PASSED")

        has_result = "result" in data
        has_error = "error" in data

        valid_error = (
            isinstance(data.get("error"), dict)
            and type(data["error"].get("code")) is int
            and isinstance(data["error"].get("message"), str)
        )

        valid_structure = (
            isinstance(data, dict)
            and data.get("jsonrpc") == "2.0"
            and data.get("id") == payload["id"]
            and (has_result != has_error)
            and (not has_error or valid_error)
        )

        results["json_rpc_valid"] = valid_structure

        if not valid_structure:
            results["error"] = "Malformed JSON-RPC response."
            print("JSON-RPC Validation: FAILED")
            return results

            results["json_rpc_valid"] = valid_structure

            if not valid_structure:
                results["error"] = "Malformed JSON-RPC response."
                print("JSON-RPC Validation: FAILED")
                return results

        print("JSON-RPC Validation: PASSED")

        if "error" in data:
            results["rpc_error"] = data["error"]
            results["error"] = "JSON-RPC request failed."

            print("JSON-RPC Error:", data["error"])

        else:
            results["block_number"] = data["result"]
            results["success"] = response.ok

            print("Blockchain Response:", data["result"])

        return results

    except requests.exceptions.Timeout:
        results["error"] = "Request timed out."
        print("ERROR: Request timed out.")

    except requests.exceptions.ConnectionError:
        results["error"] = "Could not connect to RPC endpoint."
        print("ERROR: Connection failed.")

    except requests.exceptions.RequestException as error:
        results["error"] = str(error)
        print("ERROR:", error)

    return results