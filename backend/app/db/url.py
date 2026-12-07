"""Database URL adjustments shared by the app, migrations, and the receipt reader."""


def postgresql_driver_url(url: str | None) -> str | None:
    """Use the psycopg driver for Render-style postgres URLs.

    Render hands out postgres:// and postgresql://. SQLAlchemy needs
    postgresql+psycopg:// or it tries the wrong driver. URLs that already
    name a driver, including postgresql+psycopg://, stay as they are.
    """
    if not url:
        return url
    scheme, separator, rest = url.partition("://")
    if separator != "://":
        return url
    if scheme.lower() in ("postgres", "postgresql"):
        return f"postgresql+psycopg://{rest}"
    return url


def sqlalchemy_config_url(url: str | None) -> str | None:
    """URL for Alembic's ConfigParser, which treats % as interpolation."""
    rewritten = postgresql_driver_url(url)
    if rewritten is None:
        return None
    return rewritten.replace("%", "%%")
