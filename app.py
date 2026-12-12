import streamlit as st
import os
import json
import requests
import diagnostics
from unittest.mock import Mock, patch

from dotenv import load_dotenv
from diagnostics import diagnose_rpc
from datetime import datetime, timezone
from urllib.parse import urlparse

load_dotenv()

def run_simulation(scenario, rpc_url):

    if scenario == "Connection Failure":
        mock = requests.exceptions.ConnectionError()

    elif scenario == "Request Timeout":
        mock = requests.exceptions.Timeout()

    elif scenario == "HTTP 500":
        mock = Mock(
            status_code=500,
            ok=False
        )
        mock.json.return_value = {
            "jsonrpc": "2.0",
            "id": 1,
            "result": "0x123"
        }

    elif scenario == "Invalid JSON":
        mock = Mock(
            status_code=200,
            ok=True
        )
        mock.json.side_effect = ValueError("Invalid JSON")

    elif scenario == "JSON-RPC Error":
        mock = Mock(
            status_code=200,
            ok=True
        )
        mock.json.return_value = {
            "jsonrpc": "2.0",
            "id": 1,
            "error": {
                "code": -32601,
                "message": "Method not found"
            }
        }

    with patch("diagnostics.requests.post") as mock_post:

        if isinstance(mock, Exception):
            mock_post.side_effect = mock
        else:
            mock_post.return_value = mock

        return diagnostics.diagnose_rpc(rpc_url)

def is_valid_rpc_url(url):

    try:
        parsed = urlparse(url.strip())

        return (
            parsed.scheme in ("http", "https")
            and bool(parsed.hostname)
            and not any(char.isspace() for char in url)
        )

    except ValueError:
        return False

    
def get_troubleshooting_advice(results):

    error = results.get("error", "")

    if "timed out" in error.lower():
        return (
            "Request Timeout",
            "The RPC endpoint did not respond within "
            "the allowed time.",
            "Check your internet connection or retry later."
        )

    if "connect" in error.lower():
        return (
            "Connection Failure",
            "The application could not establish "
            "a connection.",
            "Verify the endpoint URL and internet connection."
        )

    if "HTTP error" in error:
        return (
            "HTTP Error",
            f"The server returned HTTP status "
            f"{results.get('http_status')}.",
            "Check the endpoint availability and HTTP status."
        )

    if "Invalid JSON" in error:
        return (
            "Invalid JSON",
            "The server response could not be parsed as JSON.",
            "Check the upstream response and endpoint configuration."
        )

    if "Malformed JSON-RPC" in error:
        return (
            "Malformed JSON-RPC",
            "The response does not follow the expected structure.",
            "Inspect the response fields and request ID."
        )

    if results.get("rpc_error"):
        rpc_error = results["rpc_error"]

        return (
            "JSON-RPC Error",
            str(rpc_error),
            "Inspect the RPC error code and message. "
            "Check whether the requested method is supported."
        )

    if results.get("success"):
        return (
            "Connection Healthy",
            "The RPC endpoint returned a valid response.",
            "No immediate action required."
        )

    return (
        "Diagnostic Failed",
        error or "An unexpected error occurred.",
        "Review the diagnostic results and retry."
    )

st.set_page_config(
    page_title="Pocket RPC Doctor",
    page_icon="🩺",
    layout="wide"
)

st.title("Pocket RPC Doctor")
st.caption("Diagnose, test and troubleshoot Pocket RPC connections.")

st.divider()

# RPC Configuration
st.subheader("RPC Configuration")

default_url = os.getenv("POCKET_RPC_URL", "")

rpc_url = st.text_input(
    "RPC Endpoint",
    value=default_url,
    placeholder="https://eth.api.pocket.network"
)
test_mode = st.selectbox(
    "Diagnostic Mode",
    [
        "Live RPC Test",
        "Connection Failure",
        "Request Timeout",
        "HTTP 500",
        "Invalid JSON",
        "JSON-RPC Error"
    ]
)

# Run diagnostics
if st.button("Run Diagnostics", type="primary"):

    if not rpc_url.strip():
        st.error("Please enter an RPC endpoint.")

    elif not is_valid_rpc_url(rpc_url):
        st.error(
            "Invalid RPC endpoint. "
            "Enter a valid HTTP or HTTPS URL."
        )

    else:
        with st.spinner("Running diagnostics..."):

            if test_mode == "Live RPC Test":
                results = diagnose_rpc(rpc_url.strip())

            else:
                results = run_simulation(
                    test_mode,
                    rpc_url.strip()
                )
                st.warning(
                    f"Simulation Mode: {test_mode}. "
                    "This is a controlled test, not a live RPC failure."
                )


        st.divider()
        st.subheader("Diagnostic Results")

        # Overall status
        if results.get("success"):
            st.success("RPC connection is working.")

        else:
            st.error(
                results.get("error", "RPC diagnostic failed.")
            )

        # Metrics
        col1, col2, col3 = st.columns(3)

        

        col1.metric(
            "HTTP Status",
            results.get("http_status", "N/A")
        )

        col2.metric(
            "Response Time",
            f"{results.get('response_time', 'N/A')} ms"
        )

        json_status = results.get("json_valid")

        if json_status is True:
            json_display = "Passed"
        elif json_status is False:
            json_display = "Failed"
        else:
            json_display = "Not tested"

        col3.metric("JSON Validation", json_display)


        # Detailed checks
        st.subheader("Detailed Checks")

        checks = {
            "HTTP Success": results.get("http_success"),
            "Valid JSON": results.get("json_valid"),
            "Valid JSON-RPC": results.get("json_rpc_valid"),
            "Overall Success": results.get("success", False)
        }

        for name, passed in checks.items():

            if passed is True:
                st.success(f"{name}: Passed")

            elif passed is False:
                st.error(f"{name}: Failed")

            else:
                st.info(f"{name}: Not tested")

        # Error explanation
        if results.get("rpc_error"):
            st.warning(
                f"JSON-RPC Error: {results['rpc_error']}"
            )

        # Blockchain response
        if "block_number" in results:
            st.subheader("Blockchain Response")
            st.code(results["block_number"])

        st.divider()

        st.subheader("Troubleshooting Assistant")

        title, explanation, recommendation = (
            get_troubleshooting_advice(results)
        )

        st.markdown(f"### {title}")

        st.write(explanation)

        st.info(f"Recommendation: {recommendation}")

        # Download report
        st.subheader("Diagnostic Report")

        report = {
            "report_name": "Pocket RPC Doctor Diagnostic Report",
            "generated_at_utc": datetime.now(timezone.utc).isoformat(
                timespec="seconds"
            ),
            "endpoint": rpc_url.strip(),

            "summary": {
                "overall_success": results.get("success"),
                "http_status": results.get("http_status"),
                "response_time_ms": results.get("response_time")
            },

            "validation": {
                "http_success": results.get("http_success"),
                "json_valid": results.get("json_valid"),
                "json_rpc_valid": results.get("json_rpc_valid")
            },

            "blockchain_response": results.get("block_number"),

            "errors": {
                "general_error": results.get("error"),
                "json_rpc_error": results.get("rpc_error")
            },

            "troubleshooting": {
                "category": title,
                "explanation": explanation,
                "recommendation": recommendation
            },

            "complete_diagnostic_results": results
        }

        st.download_button(
            "Download Diagnostic Report",
            data=json.dumps(report, indent=4, default=str),
            file_name="pocket_rpc_diagnostic_report.json",
            mime="application/json"
        )