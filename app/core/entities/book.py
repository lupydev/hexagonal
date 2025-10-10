from dataclasses import dataclass


@dataclass
class Book:
    """Entidad de dominio que representa un libro.

    Esta es una entidad pura del dominio que contiene solo las reglas de negocio,
    sin preocuparse por detalles de persistencia o infraestructura.

    Para serializar a diccionario, usa:
    - dataclasses.asdict(book) -> Recomendado, maneja conversiones recursivas
    - book.__dict__ -> Acceso directo a los atributos

    Attributes:
        title (str): El título del libro (requerido en el dominio).
        author (str): El autor del libro (requerido en el dominio).
        description (str): Una breve descripción del libro (puede estar vacía pero siempre existe).
        id (int | None): El identificador único (None hasta que se persista).
    """

    title: str
    author: str
    description: str = ""
    id: int | None = None
