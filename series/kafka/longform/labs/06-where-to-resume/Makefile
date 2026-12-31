.PHONY: resume build down
build:
	docker compose run --rm --no-deps build mvn -B -ntp verify
resume: build
	docker compose down --volumes --remove-orphans
	docker compose up -d --wait kafka
	docker compose run --rm --no-deps build java -Dstdout.encoding=UTF-8 -jar target/where-to-resume-1.0.0.jar
	docker compose down --volumes --remove-orphans
down:
	docker compose down --volumes --remove-orphans
