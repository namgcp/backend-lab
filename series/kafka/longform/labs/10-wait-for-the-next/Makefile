.PHONY: trips build down
build:
	docker compose run --rm --no-deps build mvn -B -ntp verify
trips: build
	docker compose down --volumes --remove-orphans
	docker compose up -d --wait kafka
	docker compose run --rm --no-deps build java -Djava.awt.headless=true -Dstdout.encoding=UTF-8 -jar target/wait-for-the-next-1.0.0.jar $(if $(ONLY),--lab.only=$(ONLY))
	docker compose down --volumes --remove-orphans
down:
	docker compose down --volumes --remove-orphans
