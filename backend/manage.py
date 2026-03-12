from alembic.config import main as alembic_main


def upgrade() -> None:
    alembic_main(argv=["upgrade", "head"])


if __name__ == "__main__":
    upgrade()
