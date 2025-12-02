# Production Dockerfile for Expo web
FROM node:20-alpine

WORKDIR /app

# Copy package files
COPY package*.json ./
COPY app.json ./

# Install dependencies
RUN npm ci

# Copy source code
COPY . .

# Build Expo web
RUN npx expo export:web

# Use nginx to serve static files
FROM nginx:alpine
COPY --from=0 /app/web-build /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]

