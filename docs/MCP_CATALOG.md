# Manage MCP catalogs

Workspace administrators can register an approved endpoint, discover its tools and inspect the saved schema. The Alpha supports a constrained subset of Streamable HTTP discovery for MCP protocol `2025-11-25`. Discovery accepts bounded JSON catalogs over stateless HTTP or an explicitly approved one-use session. [MCP transport specification](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports)

## Approve and register

The host operator first reviews the endpoint and sets `AGENTIC_COMPANY_APPROVED_MCP_URLS` in the private environment for the installation. For example, an allowlist containing one placeholder endpoint looks like this.

```dotenv
AGENTIC_COMPANY_APPROVED_MCP_URLS='["https://tools.example.invalid/mcp"]'
```

Use the exact endpoint URL, including its path. Apply the updated environment using the corresponding Local or Server procedure. Then open **Settings → MCP servers**, enter that endpoint and a name, and select **Register server**. Registration records the reference. The explicit **Discover tools** action fetches the catalog.

## Review or pause discovery

- Open **Saved catalog** to inspect the tool names, descriptions, input schemas and catalog hash. The registration revision changes when its enabled state or saved catalog changes. The hash identifies the catalog contents.
- Use **Refresh catalog** to read a new catalog. When a revision conflict occurs, refresh the list to see the current registration before retrying.
- Use **Disable server** to pause discovery within the workspace. The last saved catalog remains available for inspection. Removing the endpoint from the private allowlist also prevents discovery once the changed environment is applied.
- An unsupported catalog leaves the last saved one available. Check the protocol version and that the endpoint returns JSON using the approved transport. Discovery follows at most four pages on the same endpoint, with at most 32 tools and a 64 KiB normalized catalog in total. Invalid or repeated cursors, duplicate tools and oversized catalogs reject the whole refresh.

Catalog discovery does not grant tool execution. The active development candidate includes a separately operator-classified, catalog-pinned, argument-free native MCP read capability with scoped grants and receipts. See the [scoped read operation](MCP_READ_OPERATION.md) for the exact limits and synthetic evidence. General remote arguments, credentials, SSE, writes and full protocol compatibility are not established.
