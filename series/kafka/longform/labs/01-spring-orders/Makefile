.PHONY: lunch build up consumer order consumer-stop kafka-stop kafka-start group demo down
JAVA ?= java
ORDER_ID ?= DH-001
build:
	docker compose run --rm --no-deps build mvn -B -ntp verify
up:
	docker compose up -d --wait kafka
	docker compose exec -T kafka /opt/kafka/bin/kafka-topics.sh \
	  --bootstrap-server kafka:9092 --create --if-not-exists \
	  --topic don-hang --partitions 1 --replication-factor 1
consumer:
	docker compose up -d --no-deps consumer
order:
	ORDER_ID=$(ORDER_ID) docker compose run --rm --no-deps producer
consumer-stop:
	docker compose stop consumer
kafka-stop:
	docker compose stop kafka
kafka-start:
	docker compose up -d --wait kafka
group:
	docker compose exec -T kafka /opt/kafka/bin/kafka-consumer-groups.sh --bootstrap-server kafka:9092 --group kitchen-long01 --describe
demo: build
	$(JAVA) -cp target/classes vn.backendlab.kafka.EvidenceRunner
lunch: build
	docker compose down --volumes --remove-orphans
	docker compose up -d --wait kafka
	docker compose exec -T kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server kafka:9092 --create --topic don-trua --partitions 1 --replication-factor 1
	docker compose run --rm --no-deps -e SPRING_KAFKA_BOOTSTRAP_SERVERS=kafka:9092 build java -Dstdout.encoding=UTF-8 -cp target/classes vn.backendlab.kafka.LunchDemo
	docker compose down --volumes --remove-orphans
down:
	docker compose down --volumes --remove-orphans
