# syntax=docker/dockerfile:1

###########
# Build
###########
FROM node:20-bullseye AS build
WORKDIR /usr/src/app

# Install deps first for better caching
COPY jarvis-chat-ui/package*.json ./
RUN npm ci

# Copy source and build
COPY jarvis-chat-ui/ ./
ENV NEXT_TELEMETRY_DISABLED=1
RUN npm run build

###########
# Runtime
###########
FROM gcr.io/distroless/nodejs20-debian12
WORKDIR /app

# Copy Next.js standalone output
COPY --from=build /usr/src/app/.next/standalone ./
COPY --from=build /usr/src/app/public ./public
COPY --from=build /usr/src/app/.next/static ./.next/static

# Cloud Run conventions
ENV PORT=8080 \
    NODE_ENV=production
EXPOSE 8080

CMD ["server.js"]
