.PHONY: rebalance build down
build:
	docker compose run --rm --no-deps build mvn -B -ntp verify
rebalance: build
	docker compose down --volumes --remove-orphans
	docker compose up -d --wait kafka
	docker compose run --rm --no-deps build java -Dstdout.encoding=UTF-8 -jar target/who-holds-the-book-1.0.0.jar $(if $(ONLY),--lab.only=$(ONLY))
	docker compose down --volumes --remove-orphans
down:
	docker compose down --volumes --remove-orphans
