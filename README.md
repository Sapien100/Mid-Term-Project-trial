# MOFFIT

Mobile Money Fraud Forensic Investigation Toolkit.

## Description

MOFFIT is a comprehensive toolkit designed to assist forensic investigators in detecting, reconstructing, and documenting mobile money fraud patterns. It provides tools for data ingestion, timeline reconstruction, evidence hashing, and report generation, all bundled within a Python package.

## Setup Instructions

1. Ensure you have Python 3.11+ installed.
2. Clone the repository and navigate to the project directory.
3. Install the project in editable mode using `pip`:

   ```bash
   pip install -e .
   ```

4. Alternatively, use the provided Makefile:

   ```bash
   make install
   ```

5. Copy the example environment variables file and update it as needed:

   ```bash
   cp .env.example .env
   ```

## Usage Example

To run the CLI tool and display information about the package, use:

```bash
moffit info
```
