set shell := ["bash", "-uc"]

project_name := "lmde-timeline"
version := `node -p "require('./package.json').version"`
port := "4321"

site-version:
    @echo "{{project_name}}:{{version}}"

install:
    npm ci

check: install
    npm run check

build-site: check
    npm run build

clean-site:
    rm -rf dist/ .astro/

serve-site: install
    npx astro dev --host 0.0.0.0 --port {{port}}

preview-site: build-site
    npx astro preview --host 0.0.0.0 --port {{port}}

docker-build:
    docker image build --tag="{{project_name}}:{{version}}" .

docker-serve-site: docker-build
    docker container run --rm -it \
        -v $(pwd)/data:/site/data \
        -v $(pwd)/src:/site/src \
        -v $(pwd)/public:/site/public \
        -v $(pwd)/astro.config.mjs:/site/astro.config.mjs \
        -p {{port}}:4321 \
        {{project_name}}:{{version}}

docker-build-site: docker-build
    mkdir -p dist/
    docker container run --rm -it \
        --user $(id -u):$(id -g) \
        -v $(pwd)/data:/site/data \
        -v $(pwd)/src:/site/src \
        -v $(pwd)/public:/site/public \
        -v $(pwd)/astro.config.mjs:/site/astro.config.mjs \
        -v $(pwd)/dist:/site/dist \
        {{project_name}}:{{version}} \
        sh -c "npm run check && npm run build"
