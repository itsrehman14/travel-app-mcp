
import asyncio
import httpx
import json

async def test_mcp():
    # Use the published URL
    url = "https://travel-booker-aac.replit.app/mcp"
    print(f"Connecting to {url}...")
    
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream"
    }
    
    # We allow redirects (follow_redirects=True) to handle Replit's 307
    async with httpx.AsyncClient(follow_redirects=True, verify=False) as client:
        try:
            # 1. Initialize
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {},
                    "clientInfo": {"name": "test-client", "version": "1.0.0"}
                }
            }
            print(f"Sending initialize request...")
            resp = await client.post(url, json=payload, headers=headers, timeout=15.0)
            print(f"Status: {resp.status_code}")
            
            # FastMCP with Streamable HTTP might return the response directly 
            # or start a stream. If it's a direct JSON response:
            if resp.status_code == 200:
                try:
                    data = resp.json()
                    print("✅ Initialize Success (JSON)!")
                    print(f"Server Info: {data.get('result', {}).get('serverInfo', {})}")
                except:
                    print("✅ Connection established (Stream/SSE).")
                    print(f"Headers: {dict(resp.headers)}")
                    # For streamable HTTP, the session ID is crucial
                    session_id = resp.headers.get("mcp-session-id")
                    print(f"Session ID: {session_id}")
                
                # 2. List tools
                payload = {
                    "jsonrpc": "2.0",
                    "id": 2,
                    "method": "tools/list",
                    "params": {}
                }
                
                # If we have a session ID, some implementations require it in headers
                if resp.headers.get("mcp-session-id"):
                    headers["mcp-session-id"] = resp.headers.get("mcp-session-id")
                
                print(f"\nSending tools/list request...")
                resp = await client.post(url, json=payload, headers=headers, timeout=15.0)
                if resp.status_code == 200:
                    try:
                        tools_data = resp.json()
                        tools = tools_data.get('result', {}).get('tools', [])
                        print(f"✅ Discovered {len(tools)} tools:")
                        for tool in tools:
                            print(f"- {tool.name}")
                    except:
                        print(f"Received non-JSON response: {resp.text[:100]}")
                else:
                    print(f"❌ Tools list failed: {resp.status_code}")
            else:
                print(f"❌ Initialize failed: {resp.status_code}")
                
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_mcp())
