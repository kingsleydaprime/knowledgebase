# Stage 1: everything needed to check the code, including TypeScript and the type definitions.
FROM docker.io/library/node:24-alpine AS check
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY tsconfig.json server.ts ./
RUN npx tsc

# Stage 2: only what's needed to run it. The dependencies are copied before the code, so a code change
# reuses the cached `npm ci` layer instead of installing everything again.
FROM docker.io/library/node:24-alpine
WORKDIR /app
ENV NODE_ENV=production
COPY package.json package-lock.json ./
RUN npm ci --omit=dev && npm cache clean --force
COPY --from=check /app/server.ts ./
USER node
EXPOSE 3000
CMD ["node", "server.ts"]
