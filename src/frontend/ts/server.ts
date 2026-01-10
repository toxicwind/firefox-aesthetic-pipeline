// Hyper-fast Bun WebSocket server for live CSS updates
import { serve } from "bun";

const clients = new Set();

serve({
    port: 3000,

    fetch(req, server) {
        // Upgrade to WebSocket
        if (server.upgrade(req)) {
            return; // WebSocket upgraded
        }

        // Serve minimal dashboard HTML
        return new Response(`
<!DOCTYPE html>
<html>
<head>
  <title>Firefox Liquid Glass - Live Preview</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      background: #0a0a0a;
      color: #fff;
      display: grid;
      grid-template-columns: 300px 1fr;
      height: 100vh;
    }
    .sidebar {
      background: #1a1a1a;
      padding: 20px;
      border-right: 1px solid #333;
    }
    .main {
      padding: 20px;
      overflow: auto;
    }
    .status {
      background: #2a2a2a;
      padding: 15px;
      border-radius: 8px;
      margin-bottom: 20px;
    }
    .status.active { border-left: 3px solid #0f0; }
    .preview {
      background: #1a1a1a;
      border-radius: 8px;
      padding: 20px;
    }
    .preview img {
      max-width: 100%;
      border-radius: 4px;
    }
    h1 { font-size: 18px; margin-bottom: 20px; }
    h2 { font-size: 14px; margin-bottom: 10px; opacity: 0.7; }
    .log { 
      font-family: 'Courier New', monospace;
      font-size: 12px;
      padding: 10px;
      background: #0a0a0a;
      border-radius: 4px;
      max-height: 200px;
      overflow-y: auto;
    }
    .log div { padding: 4px 0; }
    .log .reload { color: #0f0; }
    .log .error { color: #f00; }
  </style>
</head>
<body>
  <div class="sidebar">
    <h1>Firefox Liquid Glass</h1>
    <div class="status" id="status">
      <h2>Status</h2>
      <div>Connecting...</div>
    </div>
    <div class="log" id="log">
      <div>Waiting for updates...</div>
    </div>
  </div>
  <div class="main">
    <div class="preview">
      <h2>Live Preview</h2>
      <img id="preview" src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='800' height='600'%3E%3Crect fill='%23222' width='800' height='600'/%3E%3Ctext x='50%25' y='50%25' text-anchor='middle' fill='%23666' font-family='sans-serif' font-size='20'%3EWaiting for screenshot...%3C/text%3E%3C/svg%3E" />
    </div>
  </div>
  
  <script>
    const ws = new WebSocket(\`ws://\${location.host}\`);
    const status = document.getElementById('status');
    const log = document.getElementById('log');
    const preview = document.getElementById('preview');
    
    ws.onopen = () => {
      status.classList.add('active');
      status.innerHTML = '<h2>Status</h2><div>✓ Connected</div>';
      addLog('Connected to server', 'reload');
    };
    
    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      
      if (data.type === 'reload') {
        addLog(\`CSS reloaded: \${data.files} file(s)\`, 'reload');
      } else if (data.type === 'screenshot') {
        preview.src = data.url + '?t=' + Date.now();
        addLog('Screenshot updated', 'reload');
      } else if (data.type === 'error') {
        addLog(\`Error: \${data.message}\`, 'error');
      }
    };
    
    ws.onclose = () => {
      status.classList.remove('active');
      status.innerHTML = '<h2>Status</h2><div>Disconnected</div>';
      addLog('Connection lost', 'error');
    };
    
    function addLog(message, type = '') {
      const div = document.createElement('div');
      div.className = type;
      div.textContent = \`[\${new Date().toLocaleTimeString()}] \${message}\`;
      log.insertBefore(div, log.firstChild);
      
      // Keep last 50 logs
      while (log.children.length > 50) {
        log.removeChild(log.lastChild);
      }
    }
  </script>
</body>
</html>
    `, {
            headers: { "Content-Type": "text/html" }
        });
    },

    websocket: {
        open(ws) {
            clients.add(ws);
            console.log("[WS] Client connected");
        },

        close(ws) {
            clients.delete(ws);
            console.log("[WS] Client disconnected");
        },

        message(ws, message) {
            // Broadcast to all clients
            const data = JSON.parse(message);
            for (const client of clients) {
                client.send(JSON.stringify(data));
            }
        }
    }
});

console.log("[DASHBOARD] Running on http://localhost:3000");
console.log("[READY] WebSocket server active");

// Export broadcast function for external use
export function broadcast(data) {
    const message = JSON.stringify(data);
    for (const client of clients) {
        client.send(message);
    }
}
