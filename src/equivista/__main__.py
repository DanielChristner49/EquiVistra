"""Entry point so ``python -m equivista`` launches the Streamlit app."""

from pathlib import Path


def main() -> None:
    from streamlit.web import bootstrap

    app_path = str(Path(__file__).parent / "app.py")
    bootstrap.run(app_path, False, [], {})


if __name__ == "__main__":
    main()
