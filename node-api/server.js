// Zero-dependency example API (node:http only).
// Runs anywhere with Node 20+ — inside Docker or directly: node server.js
const http = require('node:http');

const port = Number(process.env.PORT || 3000);

const server = http.createServer((req, res) => {
  const send = (status, payload) => {
    const body = JSON.stringify(payload);
    res.writeHead(status, {
      'Content-Type': 'application/json',
      'Content-Length': Buffer.byteLength(body),
    });
    res.end(body);
  };
  if (req.url === '/health') return send(200, { status: 'ok' });
  if (req.url === '/') return send(200, { service: 'node-api', ok: true });
  return send(404, { error: 'not found' });
});

server.listen(port, '0.0.0.0', () => {
  console.log(`node-api listening on 0.0.0.0:${port} (NODE_ENV=${process.env.NODE_ENV || 'development'})`);
});
