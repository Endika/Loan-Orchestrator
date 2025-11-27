FROM node:18-alpine

WORKDIR /app

COPY package*.json ./
COPY fix-ajv-formats.js ./

RUN rm -rf node_modules package-lock.json && \
    npm cache clean --force && \
    npm install --legacy-peer-deps

COPY . .

EXPOSE 3000

CMD ["npm", "start"]
