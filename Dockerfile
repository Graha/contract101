FROM node:24.14.1-alpine AS builder

WORKDIR /app

# Install build essentials
RUN apk add --no-cache python3

# Copy package files
COPY package*.json ./
COPY tsconfig.json ./

# Install dependencies
RUN npm install --legacy-peer-deps

# Copy Hardhat config and contracts
COPY hardhat.config.ts ./
COPY contracts ./contracts

# Compile contracts
RUN npx hardhat compile

# Final stage
FROM node:24.14.1-alpine

WORKDIR /app

# Install Python and dependencies
RUN apk add --no-cache python3 py3-pip

COPY --from=builder /app /app

# Install Python dependencies
COPY requirements.txt ./
RUN pip3 install --no-cache-dir --break-system-packages -r requirements.txt

# Copy source code
COPY scripts ./scripts
COPY web3_integration.py ./
COPY main.py ./
COPY demo.py ./
COPY .env.anvil .env

# Expose API port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=40s --retries=3 \
  CMD node -e "require('http').get('http://localhost:8000/health', (r) => {if (r.statusCode !== 200) throw new Error(r.statusCode)})" || exit 1

# Run FastAPI
CMD ["python3", "main.py"]
