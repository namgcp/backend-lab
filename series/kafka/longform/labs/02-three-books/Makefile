.PHONY: party build down
build:
	docker compose run --rm --no-deps build mvn -B -ntp verify
party: build
	docker compose down --volumes --remove-orphans
	docker compose up -d --wait kafka
	docker compose run --rm --no-deps build java -Dstdout.encoding=UTF-8 -cp target/classes vn.backendlab.kafka.PartyDemo
	docker compose down --volumes --remove-orphans
down:
	docker compose down --volumes --remove-orphans
