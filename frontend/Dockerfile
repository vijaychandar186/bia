FROM oven/bun:1.3-alpine AS base
WORKDIR /repo

# ── install dependencies (bun reads bun.lock) ────────────────────────────────
FROM base AS deps
COPY package.json bun.lock ./
COPY apps/web/package.json apps/web/package.json
COPY packages/ui/package.json packages/ui/package.json
RUN bun install --frozen-lockfile

# ── build static assets (Node.js avoids bun's react-dom/server.bun.js shim) ──
FROM node:22-alpine AS build
WORKDIR /repo
# Copy all node_modules installed by bun (root + workspace-level)
COPY --from=deps /repo/node_modules ./node_modules
COPY --from=deps /repo/apps/web/node_modules ./apps/web/node_modules
COPY --from=deps /repo/packages/ui/node_modules ./packages/ui/node_modules
COPY . .
ENV VITE_API_BASE=""
WORKDIR /repo/apps/web
# Run react-router CLI via node (not bun) so react-dom/server → server.node.js
RUN node node_modules/.bin/react-router build

# ── production: nginx serves the static output ────────────────────────────────
FROM nginx:1.27-alpine AS runner
COPY --from=build /repo/apps/web/build/client /usr/share/nginx/html

# Fallback all routes to index.html for client-side routing
RUN printf 'server {\n\
    listen 3000;\n\
    root /usr/share/nginx/html;\n\
    index index.html;\n\
    location / {\n\
        try_files $uri $uri/ /index.html;\n\
    }\n\
}\n' > /etc/nginx/conf.d/default.conf

EXPOSE 3000
