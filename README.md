# Hexagonal Architecture - Book Management API

[![Python 3.13+](https://img.shields.io/badge/python-3.13+-blue.svg)](https://www.python.org/downloads/)
[![Code style: ruff](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/astral-sh/ruff)
[![Tests: 82 passing](https://img.shields.io/badge/tests-82%20passing-success.svg)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Un ejemplo completo de **Arquitectura Hexagonal (Puertos y Adaptadores)** implementado con **FastAPI**, **SQLModel** y **TDD** (Test-Driven Development).

## 🏗️ Arquitectura

Este proyecto implementa Clean Architecture / Hexagonal Architecture con separación clara de responsabilidades:

```
hexagonal/
├── app/                          # Código de aplicación
│   ├── core/                     # Capa de dominio (reglas de negocio)
│   │   ├── entities/             # Entidades del dominio
│   │   ├── repositories/         # Puertos (interfaces abstractas)
│   │   └── services/             # Servicios de dominio
│   ├── infrastructure/           # Capa de infraestructura (adaptadores)
│   │   ├── db/                   # Adaptador de base de datos
│   │   ├── models/               # Modelos de SQLModel
│   │   ├── schemas/              # Schemas de Pydantic
│   │   ├── use_cases/            # Casos de uso (implementaciones)
│   │   └── dependencies/         # Dependency injection
│   └── interface/                # Capa de interfaz (API)
│       └── api/                  # REST API con FastAPI
│           └── routes/           # Endpoints HTTP
└── test/                         # Suite de pruebas (82 tests)
    ├── core/                     # Tests unitarios del dominio
    ├── infrastructure/           # Tests de integración
    └── interface/                # Tests E2E de API
```

### Principios Aplicados

- **SOLID**: Single Responsibility, Open/Closed, Liskov Substitution, Interface Segregation, Dependency Inversion
- **DDD**: Domain-Driven Design con entidades ricas y servicios de dominio
- **TDD**: Test-Driven Development con 82 tests (37 unitarios, 30 integración, 15 E2E)
- **Dependency Injection**: Inyección de dependencias para desacoplamiento
- **Repository Pattern**: Abstracción de acceso a datos

## 🚀 Quick Start

### Prerrequisitos

- Python 3.11 o superior
- **UV** para gestión de dependencias (recomendado)

### Instalación

```bash
# 1. Instalar UV (si no lo tienes)
curl -LsSf https://astral.sh/uv/install.sh | sh

# 2. Clonar repositorio
git clone https://github.com/lupydev/hexagonal.git
cd hexagonal

# 3. Instalar dependencias con UV
uv sync

# 4. Verificar configuración
python check_setup.py
```

### Ejecutar Aplicación

```bash
# Con Make
make run

# O con UV directamente
uv run uvicorn app.main:app --reload

# O con el CLI de FastAPI
fastapi run dev
```

La API estará disponible en:

- **API**: http://localhost:8000
- **Docs**: http://localhost:8000/docs
- **Redoc**: http://localhost:8000/redoc

### Ejecutar Tests

```bash
# Todos los tests (82 en ~0.6 segundos)
make test

# Tests específicos
uv run pytest test/core/
uv run pytest test/infrastructure/
uv run pytest test/interface/
```

## 📋 API Endpoints

### Books

| Método | Endpoint             | Descripción             |
| ------ | -------------------- | ----------------------- |
| POST   | `/api/v1/books/`     | Crear libro nuevo       |
| GET    | `/api/v1/books/`     | Listar todos los libros |
| GET    | `/api/v1/books/{id}` | Obtener libro por ID    |
| PUT    | `/api/v1/books/{id}` | Actualizar libro        |
| DELETE | `/api/v1/books/{id}` | Eliminar libro          |

### Ejemplo de Request

```bash
# Crear libro
curl -X POST "http://localhost:8000/api/v1/books/" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Clean Architecture",
    "author": "Robert C. Martin",
    "description": "A guide to software structure and design"
  }'

# Listar libros
curl "http://localhost:8000/api/v1/books/"

# Obtener libro
curl "http://localhost:8000/api/v1/books/1"

# Actualizar libro
curl -X PUT "http://localhost:8000/api/v1/books/1" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Clean Architecture - Updated",
    "author": "Robert C. Martin",
    "description": "Updated description"
  }'

# Eliminar libro
curl -X DELETE "http://localhost:8000/api/v1/books/1"
```

## 🧪 Testing

El proyecto tiene **82 tests** pasando al 100%:

- **37 tests unitarios**: Lógica de dominio pura
- **30 tests de integración**: Casos de uso y repositorios
- **15 tests E2E**: Endpoints de API completos

```bash
# Ejecutar todos los tests
make test  # o: uv run pytest

# Solo tests unitarios
uv run pytest test/core/

# Solo tests de integración
uv run pytest test/infrastructure/

# Solo tests E2E
uv run pytest test/interface/

# Test específico
uv run pytest test/core/entities/test_book.py::TestBook::test_book_creation
```

## 🔧 Development

### Make Commands

El proyecto incluye un Makefile simplificado con comandos esenciales usando UV:

```bash
make help       # Ver todos los comandos disponibles
make install    # Instalar dependencias con uv sync
make test       # Ejecutar tests
make lint       # Verificar código con Ruff
make format     # Formatear código con Ruff
make check      # Ejecutar: lint + format + tests
make run        # Ejecutar servidor
make clean      # Limpiar archivos generados
```

## 🔄 CI/CD

El proyecto usa **GitHub Actions** para CI/CD simplificado:

**3 Jobs Esenciales**:

1. **Lint & Format**: Ruff linting y formatting check
2. **Tests**: Ejecuta los 82 tests en Python 3.13
3. **CI Status**: Job agregador para branch protection

**Características**:

- ✅ Usa UV para instalación ultra-rápida de dependencias
- ✅ Se ejecuta en cada push/PR a `main` y `develop`
- ✅ Caché automático de dependencias
- ✅ Pipeline simple y mantenible

## 📊 Calidad de Código

El proyecto mantiene altos estándares de calidad:

```bash
# Verificar todo antes de commit
make check
```

**Métricas actuales**:

- ✅ 82/82 tests pasando (100%)
- ✅ 0 errores de linting
- ✅ Código formateado consistentemente
- ✅ Tiempo de tests: ~0.6 segundos

## 🛠️ Stack Tecnológico

### Core

- **FastAPI**: Framework web moderno y rápido
- **SQLModel**: ORM basado en Pydantic y SQLAlchemy
- **Pydantic**: Validación de datos con type hints
- **SQLite**: Base de datos (fácil de cambiar por PostgreSQL/MySQL)

### Development

- **UV**: Gestor de dependencias ultra-rápido
- **pytest**: Framework de testing
- **Ruff**: Linter y formatter en una sola herramienta

### CI/CD

- **GitHub Actions**: CI/CD pipeline automatizado

## 🤝 Contributing

1. Fork el proyecto
2. Crea tu feature branch (`git checkout -b feature/amazing-feature`)
3. Asegúrate de que todo pase (`make check`)
4. Commit tus cambios (`git commit -m 'feat: add amazing feature'`)
5. Push a la branch (`git push origin feature/amazing-feature`)
6. Abre un Pull Request

**Checklist antes de PR**:

```bash
make check  # Ejecuta: lint + format + tests
```

Esto verifica que:

- ✅ Todos los tests pasen (82/82)
- ✅ El código esté bien formateado (Ruff)
- ✅ No haya errores de linting (Ruff)

## 📄 License

Este proyecto está licenciado bajo la Licencia MIT - ver el archivo [LICENSE](LICENSE) para detalles.

## 👤 Author

Luis Guzmán - [@lupydev](https://github.com/lupydev)

## 🙏 Acknowledgments

- Inspirado en Clean Architecture de Robert C. Martin
- Hexagonal Architecture de Alistair Cockburn
- Domain-Driven Design de Eric Evans
