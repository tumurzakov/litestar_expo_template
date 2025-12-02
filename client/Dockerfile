# Build stage
FROM ghcr.io/cirruslabs/flutter:stable AS build

WORKDIR /app

# Copy pubspec files first (for better caching)
COPY pubspec.yaml ./

# Copy source code (including generated API client)
COPY . .

# Enable web platform
RUN flutter create . --platforms web

# Get dependencies
RUN flutter pub get

# Build Flutter web app
RUN flutter build web --release

# Production stage
FROM nginx:alpine

# Copy built files from build stage
COPY --from=build /app/build/web /usr/share/nginx/html

# Copy nginx configuration
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
