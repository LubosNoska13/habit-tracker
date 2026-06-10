# Stage 1: build the React app
FROM node:18-alpine AS build

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .
RUN npm run build

# Stage 2: serve the static build with Caddy (also the reverse proxy)
FROM caddy:2-alpine

COPY --from=build /app/dist /srv
