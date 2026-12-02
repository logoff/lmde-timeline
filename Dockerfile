FROM node:24-alpine

WORKDIR /site

# copy project files and install dependencies
COPY package.json package-lock.json ./
RUN npm ci \
    # caches de Astro/Vite escribibles para poder correr con --user (ficheros de dist/ con tu usuario)
    && mkdir -p node_modules/.astro .astro \
    && chmod -R a+rwX node_modules/.astro .astro

COPY . .

EXPOSE 4321

CMD ["npx", "astro", "dev", "--host", "0.0.0.0", "--port", "4321"]
