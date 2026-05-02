"""Application entrypoint."""

from poem2song.presentation.cli import main as cli_main


def main() -> int:
    """Run the CLI entrypoint."""
    return cli_main()


if __name__ == "__main__":
    raise SystemExit(main())
