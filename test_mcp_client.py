
import asyncio
import httpx
from mcp import ClientSession
from mcp.client.http import HttpClientTransport

async def main():
    # Try connecting to the localhost backend directly first to verify if it's up
    # Then try the public URL.
    urls = [
        "http://localhost:8000/mcp",
        "https://travel-booker-aac.replit.app/mcp"
    ]
    
    for url in urls:
        print(f"\n--- Testing Connection to {url} ---")
        try:
            # We use a longer timeout for the public URL
            async with HttpClientTransport(url) as transport:
                async with ClientSession(transport) as session:
                    await session.initialize()
                    print(f"✅ Successfully initialized session on {url}!")
                    
                    # List tools
                    tools = await session.list_tools()
                    print(f"Discovered {len(tools.tools)} tools:")
                    for tool in tools.tools:
                        print(f"- {tool.name}")
                    break # If one works, we are good
        except Exception as e:
            print(f"❌ Error connecting to {url}: {e}")

if __name__ == "__main__":
    asyncio.run(main())
