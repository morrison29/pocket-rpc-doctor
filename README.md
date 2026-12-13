# Pocket RPC Doctor

A lightweight RPC diagnostic tool built with Python and Streamlit to help Web3 developers test, diagnose and troubleshoot Pocket Network RPC connections.

## About

Pocket RPC Doctor helps developers identify common RPC connection problems without manually inspecting every response.

It tests an RPC endpoint, validates its HTTP and JSON-RPC responses, identifies errors and provides troubleshooting recommendations.

The project uses Pocket Public RPC as its primary endpoint.

## Features

- **RPC Connectivity Testing:** Check whether an RPC endpoint is reachable.
- **HTTP Diagnostics:** Identify HTTP errors and unsuccessful responses.
- **JSON Validation:** Detect responses that cannot be parsed as JSON.
- **JSON-RPC Validation:** Check response structure, request IDs and error objects.
- **Timeout Detection:** Identify requests that exceed the allowed response time.
- **Troubleshooting Assistant:** Explain detected problems and suggest possible solutions.
- **Diagnostic Reports:** Download detailed results in JSON format.
- **Endpoint Validation:** Reject malformed RPC URLs before testing.
- **Simulation Modes:** Test controlled failure scenarios without depending on actual RPC failures.

## Technologies

- Python
- Streamlit
- Requests
- python-dotenv
- unittest

## Installation

### 1. Clone the repository

```bash
git clone <https://github.com/morrison29/pocket-rpc-doctor.git>
cd pocket-rpc-doctor
```

### 2. Create a virtual environment

Windows PowerShell:

```powershell
python -m venv venv
```

### 3. Activate the environment

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```powershell
pip install streamlit requests python-dotenv
```

## Configuration

Create a `.env` file in the project root:

```env
POCKET_RPC_URL=https://eth.api.pocket.network
```

Keep your `.env` file private. Do not commit credentials or private endpoint URLs to GitHub.

## Running the Application

Start the Streamlit dashboard:

```powershell
streamlit run app.py
```

The application will open in your browser.

Enter your RPC endpoint, select a diagnostic mode and click **Run Diagnostics**.

## Available Diagnostic Modes

| Mode | Purpose |
|---|---|
| Live RPC Test | Tests an actual RPC endpoint. |
| Connection Failure | Simulates a connection failure. |
| Request Timeout | Simulates a timeout. |
| HTTP 500 | Simulates an HTTP server error. |
| Invalid JSON | Simulates an invalid JSON response. |
| JSON-RPC Error | Simulates a JSON-RPC method error. |

**Note:** Simulation modes use controlled mock responses. They do not represent actual Pocket Network failures.

## Running Tests

Run the automated test suite:

```powershell
python -m unittest test_diagnostics.py -v
```

The tests cover connection failures, timeouts, HTTP errors, invalid JSON and JSON-RPC validation.

## Diagnostic Reports

Pocket RPC Doctor allows users to download diagnostic reports in JSON format.

Reports include:

- RPC endpoint
- Generation timestamp
- HTTP status
- Response time
- JSON and JSON-RPC validation results
- Blockchain response
- Detected errors
- Troubleshooting explanations and recommendations

## Current Limitations

- The current live diagnostic request uses Ethereum's `eth_blockNumber` method.
- Diagnostic results depend on the availability and response of the configured RPC endpoint.
- Simulation modes use mocked responses for controlled testing.
- A valid URL does not guarantee that an RPC endpoint is reachable or operational.

## Project Goal

The goal is to make RPC troubleshooting easier for beginner Web3 developers by turning technical response errors into understandable diagnostic information and practical recommendations.

Built as a Pocket Network ecosystem contribution.

## Product Walkthrough

Pocket RPC Doctor helps developers identify RPC connectivity and response issues through live testing and controlled simulations.

### 1. Live RPC Test

The tool sends a request to Pocket's public Ethereum RPC endpoint and checks the HTTP response, JSON validity, and JSON-RPC response.

![Live RPC Success](screenshots/01-live-rpc-success.png)

### 2. HTTP 500 Simulation

Demonstrates how the tool identifies an HTTP server error and provides troubleshooting guidance.

![HTTP 500 Simulation](screenshots/03-http-500.png)

### 3. Invalid JSON Simulation

Demonstrates how the tool detects an invalid JSON response even when the HTTP request succeeds.

![Invalid JSON](screenshots/04-invalid-json.png)

### 4. JSON-RPC Error Simulation

Demonstrates how the tool identifies JSON-RPC application-level errors.

![JSON-RPC Error](screenshots/02-json-rpc-error.png)

### 5. Troubleshooting Assistant

Provides an explanation of detected errors and practical recommendations.

![Troubleshooting Assistant](screenshots/07-troubleshooting-assistant.png)

### Diagnostic Report

Users can download a JSON report containing diagnostic results, validation details, errors, and troubleshooting recommendations.

Example report: `reports/06-http-500-diagnostic-report.json`

> Note: HTTP 500, invalid JSON, and JSON-RPC error scenarios are controlled simulations. They do not represent actual failures of Pocket's public RPC infrastructure.