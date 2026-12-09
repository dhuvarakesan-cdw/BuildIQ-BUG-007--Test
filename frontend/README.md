# Personal Task List frontend

Run these commands from `frontend/`:

- `npm ci` installs the locked dependencies.
- `npm run dev -- --host 127.0.0.1 --port 8080` starts the local preview at `/`.
  The server also accepts `HOST` and `PORT` environment variables.
- `npm run build` produces `dist/index.html` and its bundled assets. Serve the
  entire `dist/` directory together.
- `npm run typecheck`, `npm run lint`, and `npm test` check the TypeScript source,
  lint rules, and colocated Jest tests, respectively.

Provisional choices pending ARC-OQ-003: Node.js 20.20.2 and npm 10.8.2 for the
builder run, React 19, TypeScript 5.9, webpack 5 with webpack-dev-server 5,
ESLint 10, and Jest 30. The lockfile records the exact package versions.

Local preview is not the pilot release. The production artifact targets the
existing company-network/VPN-restricted HTTPS static host. Exact origins and
paths are pending ARC-OQ-004; FEAT-002 covers release gates.
