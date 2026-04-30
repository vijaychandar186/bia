# This app is part of a Bun workspace monorepo.
# Build it from the workspace root instead:
#
#   docker build -f frontend/Dockerfile frontend/
#
# See docker-compose.yml in the project root for the full stack.

FROM oven/bun:1.3-alpine AS base
WORKDIR /repo

FROM base AS deps
COPY package.json bun.lock ../../
COPY package.json ./
RUN cd ../.. && bun install --frozen-lockfile

FROM deps AS build
COPY . .
ENV VITE_API_BASE=""
RUN bun run build

FROM oven/bun:1.3-alpine AS runner
WORKDIR /app
COPY --from=build /repo/apps/web/build ./build
COPY --from=build /repo/apps/web/package.json ./package.json
COPY --from=build /repo/node_modules ./node_modules
ENV PORT=3000
EXPOSE 3000
CMD ["bun", "run", "start"]
