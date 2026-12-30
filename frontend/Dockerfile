FROM node:24-slim

ENV NODE_ENV=development

WORKDIR /app

COPY package*.json ./

RUN --mount=type=secret,id=build_ca if [ -f /run/secrets/build_ca ]; then export NODE_EXTRA_CA_CERTS=/run/secrets/build_ca; fi && npm ci --no-audit && npm cache clean --force

COPY . .

EXPOSE 3000

CMD ["npm", "run", "dev"]