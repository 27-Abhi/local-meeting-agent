from __future__ import annotations

import os

from app.mcp.server import mcp


if __name__ == "__main__":
    transport = os.getenv("MCP_TRANSPORT", "stdio")
    mount_path = os.getenv("MCP_MOUNT_PATH", "/mcp")
    mcp.run(transport=transport, mount_path=mount_path)
