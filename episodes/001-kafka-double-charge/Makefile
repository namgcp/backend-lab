.PHONY: setup setup-video up demo video down
setup:
	@test -d .venv || uv venv --python 3.13 .venv
	uv pip install --python .venv/bin/python -r requirements.txt
setup-video: setup
	uv pip install --python .venv/bin/python -r requirements-video.txt
up:
	docker compose up -d --wait
demo: setup up
	.venv/bin/python run_demo.py
video: setup-video
	.venv/bin/python generate_voice.py
	.venv/bin/python render_video.py
	.venv/bin/python verify_media.py
down:
	docker compose down
