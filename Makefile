.PHONY: up down build logs restart clean health

up: ## Start all services
	docker compose up -d --build

down: ## Stop all services
	docker compose down

build: ## Rebuild images without cache
	docker compose build --no-cache

logs: ## Tail logs from all services
	docker compose logs -f

restart: ## Restart all services
	docker compose restart

clean: ## Stop services and remove volumes
	docker compose down -v

health: ## Check service health
	@echo "--- backend ---"
	@curl -s http://localhost:3001/health | python3 -m json.tool 2>/dev/null || echo "unavailable"
	@echo "\n--- frontend ---"
	@curl -s http://localhost:3000/health | python3 -m json.tool 2>/dev/null || echo "unavailable"

help: ## Show available targets
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}'
