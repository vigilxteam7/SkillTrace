"""Command-line seeding helper.

    python -m backend.seed           # fill empty tables only (safe)
    python -m backend.seed --reset   # DELETE all data, then reseed (development)
"""
import sys

from dotenv import load_dotenv

load_dotenv()

from backend import create_app  # noqa: E402
from backend.services.seed_service import reset_and_seed, seed_all  # noqa: E402


def main() -> None:
    reset = "--reset" in sys.argv
    app = create_app()
    with app.app_context():
        summary = reset_and_seed() if reset else seed_all()
        print("Seed complete:" if not reset else "Database reset and reseeded:")
        for key, value in summary.items():
            print(f"  {key}: {value}")
        if reset:
            print("\nDemo logins: <name>@skilltrace.demo  /  Demo@1234")


if __name__ == "__main__":
    main()
