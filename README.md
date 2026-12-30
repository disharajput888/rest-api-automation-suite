# REST API Automation Suite
AI-assisted personal portfolio project. Inventory JSON service and independent API contract tests in Python using Playwright APIRequestContext. Covers create/read/delete, schema and content type, duplicate data, invalid payloads, and missing resources. Each test starts a fresh local server.

```sh
pip install -r requirements.txt
python -m unittest -v
```
No browser installation or external API credentials required. Demo storage is in memory; not a production inventory system.

Verification: all six API contract tests passed locally.
