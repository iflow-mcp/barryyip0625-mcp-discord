#!/usr/bin/env python3
import asyncio
import json
import sys

async def test_mcp():
    proc = await asyncio.create_subprocess_exec(
        'node', 'build/index.js',
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )
    
    await asyncio.sleep(2)
    
    # Initialize
    init_req = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "clientInfo": {"name": "test", "version": "1.0.0"}
        }
    }
    
    proc.stdin.write(json.dumps(init_req).encode() + b'\n')
    await proc.stdin.drain()
    
    # Read responses, skip log notifications
    for _ in range(10):
        line = await proc.stdout.readline()
        if not line:
            break
        try:
            resp = json.loads(line.decode())
            if resp.get('id') == 1:
                print(f"✅ Initialize successful")
                break
        except:
            continue
    
    # List tools
    list_req = {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/list",
        "params": {}
    }
    
    proc.stdin.write(json.dumps(list_req).encode() + b'\n')
    await proc.stdin.drain()
    
    # Read responses
    for _ in range(10):
        line = await proc.stdout.readline()
        if not line:
            break
        try:
            resp = json.loads(line.decode())
            if resp.get('id') == 2 and 'result' in resp:
                tools = resp['result'].get('tools', [])
                print(f"✅ Found {len(tools)} tools")
                for tool in tools:
                    print(f"   - {tool['name']}")
                proc.terminate()
                return True
        except:
            continue
    
    proc.terminate()
    return False

if __name__ == '__main__':
    success = asyncio.run(test_mcp())
    sys.exit(0 if success else 1)