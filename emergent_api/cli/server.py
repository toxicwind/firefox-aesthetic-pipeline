import os
import sys

def cmd_server(args):
    """Start the API server"""
    import uvicorn
    host = args.host or "0.0.0.0"
    port = args.port or 8000
    
    # Use relative import for the app string
    uvicorn.run("emergent_api.server:app", host=host, port=port, reload=args.reload)
