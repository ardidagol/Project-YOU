FROM node:22-alpine AS builder

WORKDIR /app

# Salin package.json dan package-lock.json
COPY package*.json ./
RUN npm install --ignore-scripts

# Salin seluruh kode frontend
COPY . .

# Generate types dan build Nuxt 3 untuk production
RUN npx nuxt prepare && npm run build

# =========================================================================
# RUNNER STAGE
# =========================================================================
FROM node:22-alpine AS runner

WORKDIR /app

ENV NODE_ENV=production
ENV PORT=3000
ENV HOST=0.0.0.0

# Ambil bundle hasil build
COPY --from=builder /app/.output ./.output

EXPOSE 3000

CMD ["node", ".output/server/index.mjs"]
