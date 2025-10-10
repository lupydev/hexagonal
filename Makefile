.PHONY: help install test lint format clean run dev

# Variables
UV := uv
PYTEST := uv run pytest
RUFF := uv run ruff

help: ## Mostrar esta ayuda
	@echo "Comandos disponibles:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Instalar dependencias con UV
	$(UV) sync
	@echo "✅ Dependencias instaladas con UV"

test: ## Ejecutar todos los tests
	$(PYTEST) -v
	@echo "✅ Tests completados"

test-watch: ## Ejecutar tests en modo watch
	$(PYTEST) -f -v
	@echo "👀 Watching tests..."

lint: ## Ejecutar linter (Ruff)
	$(RUFF) check .
	@echo "✅ Linting completado"

lint-fix: ## Ejecutar linter y auto-fix
	$(RUFF) check . --fix
	@echo "✅ Linting con auto-fix completado"

format: ## Formatear código con Ruff
	$(RUFF) format .
	@echo "✅ Formateo completado"

format-check: ## Verificar formato sin modificar
	$(RUFF) format --check .
	@echo "✅ Verificación de formato completada"

clean: ## Limpiar archivos generados
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	rm -f books.db
	@echo "✅ Limpieza completada"

run: ## Ejecutar servidor de desarrollo
	$(UV) run uvicorn app.main:app --reload
	@echo "🚀 Servidor corriendo en http://localhost:8000"

dev: ## Ejecutar servidor con logs detallados
	$(UV) run uvicorn app.main:app --reload --log-level debug
	@echo "🚀 Servidor de desarrollo corriendo"

check: lint format-check test ## Ejecutar todas las validaciones
	@echo "✅ ✅ ✅ Todas las validaciones pasaron"

db-reset: ## Resetear base de datos
	rm -f books.db
	@echo "✅ Base de datos reseteada"

# Atajos
t: test ## Atajo para test
l: lint ## Atajo para lint
f: format ## Atajo para format
r: run ## Atajo para run
c: clean ## Atajo para clean
