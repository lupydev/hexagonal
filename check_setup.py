#!/usr/bin/env python3
"""
Script para verificar que el entorno de desarrollo está configurado correctamente.
Ejecutar: python check_setup.py
"""

import subprocess
import sys
from pathlib import Path


def run_command(cmd: str) -> tuple[bool, str]:
    """Ejecutar comando y retornar resultado."""
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30,
        )
        return result.returncode == 0, result.stdout + result.stderr
    except subprocess.TimeoutExpired:
        return False, "Timeout"
    except Exception as e:
        return False, str(e)


def check_python_version() -> bool:
    """Verificar versión de Python."""
    version = sys.version_info
    print(f"🐍 Python version: {version.major}.{version.minor}.{version.micro}")

    if version.major == 3 and version.minor >= 11:
        print("   ✅ Python 3.11+ detected")
        return True
    print("   ❌ Python 3.11+ required")
    return False


def check_file_exists(filepath: str, description: str) -> bool:
    """Verificar que un archivo existe."""
    path = Path(filepath)
    exists = path.exists()

    if exists:
        print(f"   ✅ {description}: {filepath}")
    else:
        print(f"   ❌ {description} missing: {filepath}")

    return exists


def check_command_available(cmd: str, package: str, required: bool = True) -> bool:
    """Verificar que un comando está disponible."""
    success, _ = run_command(f"{cmd} --version")

    if success:
        print(f"   ✅ {package} available")
    elif required:
        print(f"   ❌ {package} not found (install with: uv sync)")
    else:
        print(f"   ⚠️  {package} not found (optional - only needed for CI)")

    return success if required else True  # Si es opcional, no falla


def check_python_package(package: str, required: bool = True) -> bool:
    """Verificar que un paquete de Python está instalado."""
    success, _ = run_command(f"python -c 'import {package}'")

    if success:
        print(f"   ✅ {package} installed")
    elif required:
        print(f"   ❌ {package} not found (install with: uv sync)")
    else:
        print(f"   ⚠️  {package} not found (optional)")

    return success if required else True


def run_quick_tests() -> bool:
    """Ejecutar tests rápidos."""
    print("\n🧪 Running quick tests...")
    success, output = run_command("pytest test/core/entities/test_book.py -v")

    if success:
        print("   ✅ Quick tests passed")
        return True
    print("   ❌ Quick tests failed")
    print(f"   Output: {output[:200]}")
    return False


def check_linting() -> bool:
    """Verificar linting."""
    print("\n🔍 Checking code quality...")
    success, _ = run_command("ruff check app --quiet")

    if success:
        print("   ✅ No linting errors")
        return True
    print("   ⚠️  Linting errors found (run: make lint-fix)")
    return False


def main() -> None:
    """Ejecutar todas las verificaciones."""
    print("=" * 60)
    print("🔧 Verificando configuración del entorno de desarrollo")
    print("=" * 60)

    checks = []

    # Python version
    print("\n1️⃣  Verificando versión de Python...")
    checks.append(check_python_version())

    # Archivos esenciales
    print("\n2️⃣  Verificando archivos esenciales...")
    checks.append(check_file_exists("pyproject.toml", "pyproject.toml"))
    checks.append(check_file_exists(".github/workflows/ci.yml", "GitHub Actions CI"))
    checks.append(check_file_exists("Makefile", "Makefile"))

    # Estructura del proyecto
    print("\n3️⃣  Verificando estructura del proyecto...")
    checks.append(check_file_exists("app/main.py", "Main app"))
    checks.append(check_file_exists("app/core/entities/book.py", "Book entity"))
    checks.append(check_file_exists("test/core/entities/test_book.py", "Book tests"))

    # Herramientas de desarrollo
    print("\n4️⃣  Verificando herramientas de desarrollo...")
    checks.append(check_command_available("pytest", "pytest", required=True))
    checks.append(check_command_available("ruff", "ruff", required=True))
    check_command_available("mypy", "mypy", required=False)  # Opcional
    check_command_available("bandit", "bandit", required=False)  # Opcional

    # Dependencias del proyecto
    print("\n5️⃣  Verificando dependencias del proyecto...")
    checks.append(check_python_package("fastapi", required=True))
    checks.append(check_python_package("sqlmodel", required=True))
    checks.append(check_python_package("pydantic", required=True))

    # Tests rápidos
    if all(checks):  # Solo si todas las verificaciones básicas pasaron
        checks.append(run_quick_tests())
        check_linting()  # Verificar pero no requerirlo
        # No agregar linting a checks - puede tener warnings menores

    # Resumen
    print("\n" + "=" * 60)
    total = len(checks)
    passed = sum(checks)
    percentage = (passed / total) * 100

    print(
        f"📊 Resumen: {passed}/{total} verificaciones esenciales pasadas ({percentage:.0f}%)"
    )

    if percentage == 100:
        print("🎉 ✅ Entorno configurado correctamente!")
        print("\n🚀 Próximos pasos:")
        print("   - Ejecutar servidor: make run")
        print("   - Ejecutar tests: make test")
        print("   - Formatear código: make format")
        print("   - Ver documentación: cat README.md")
        print(
            "\n💡 Tip: El CI ejecutará validaciones adicionales automáticamente en GitHub"
        )
    elif percentage >= 80:
        print("⚠️  Configuración casi completa")
        print("\n📝 Para completar la configuración:")
        print("   - Instalar dependencias: pip install -e '.[dev]'")
        print("   - Ejecutar tests: make test")
    else:
        print("❌ Configuración incompleta")
        print("\n📝 Acciones recomendadas:")
        print("   1. Asegurar Python 3.11+")
        print("   2. Instalar dependencias: pip install -e '.[dev]'")
        print("   3. Ejecutar tests: make test")

    print("=" * 60)

    sys.exit(0 if percentage == 100 else 1)


if __name__ == "__main__":
    main()
