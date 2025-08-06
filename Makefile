INTERACTIVE := $(shell [ -t 0 ] && echo -it)
DOCKER_FILE := ./Dockerfile

ARCH := linux/$(shell arch | sed s/i386/amd64/)
DOCKER_TAG := ${shell basename $$PWD}
DOCKER_TAG_PROD := $(DOCKER_TAG)-prod
DOCKER_ARGS := -v $(shell pwd)/app:/app $(INTERACTIVE) --rm
DOCKER_ARGS_DEV := $(DOCKER_ARGS) -p 5000:5000
DOCKER_ARGS_PROD := $(INTERACTIVE) -p 80:80
BASH := docker run $(DOCKER_ARGS) $(DOCKER_TAG) /bin/bash
BASH_DEV := docker run --env-file .env $(DOCKER_ARGS_DEV) $(DOCKER_TAG) /bin/bash
BASH_PROD := docker run --env-file .env -p 80:80 $(DOCKER_TAG_PROD)

.PHONY: init
init:
	docker build -t $(DOCKER_TAG) -f $(DOCKER_FILE) --platform $(ARCH) .

.PHONY: shell
shell:
	$(BASH_DEV)

.PHONY: dev
dev:
	docker run -p 80:80 --env-file .env -d $(DOCKER_TAG)

.PHONY: prod
prod:
	docker run $(DOCKER_ARGS_PROD) --env-file .env --rm $(DOCKER_TAG)

.PHONY: start
start:
	docker run --env-file .env -p 80:5000 -it --entrypoint /bin/sh $(DOCKER_TAG)

.PHONY: create
create: init
	docker create -p 5000:5000 --name $(DOCKER_TAG) $(DOCKER_TAG)

.PHONY: clean
clean: 
	-@rm -rf ./build 2>/dev/null || true

.PHONY: test
test:
	docker exec -it $(DOCKER_TAG) flask test

.PHONY: stop
stop:
	docker stop $(DOCKER_TAG)
	docker rm $(DOCKER_TAG)
