.PHONY: setup up kitchen order demo down
TOPIC = don-hang
MON ?= Phở bò
setup:
	@test -d .venv || uv venv --python 3.13 .venv
	uv pip install --python .venv/bin/python -r requirements.txt
up: setup
	docker compose up -d --wait
	docker compose exec -T kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 --create --if-not-exists --topic $(TOPIC) --partitions 1 --replication-factor 1
kitchen:
	.venv/bin/python kitchen.py
order:
	.venv/bin/python order.py "$(MON)"
demo: up
	.venv/bin/python run_demo.py
down:
	docker compose down
