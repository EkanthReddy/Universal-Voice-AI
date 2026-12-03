.PHONY: up down logs test

up:
	docker compose -f docker-compose.yml up --build

down:
	docker compose -f docker-compose.yml down

logs:
	docker compose -f docker-compose.yml logs -f

test:
	cd backend && python -m pytest -q
