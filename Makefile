DOCKER_COMPOSE_FILE=docker-compose.yml
APP_FOLDER=app/
APP_NAME=pdf-summary-api

run:
	docker-compose -f $(DOCKER_COMPOSE_FILE) up --build -d

stop:
	docker-compose -f $(DOCKER_COMPOSE_FILE) stop

logs-app:
	docker logs -f $(APP_NAME)-app

lint:
	uv run ruff format
	uv run ruff check --fix
	uv run pytest .

migrations-up:
	uv run alembic upgrade head

migrations-new:
	@if [ -z "$(m)" ]; then \
		read -p "Migration message: " msg; \
	else \
		msg="$(m)"; \
	fi; \
	uv run alembic revision --autogenerate -m "$$msg"

migrations-down:
	uv run alembic downgrade -1