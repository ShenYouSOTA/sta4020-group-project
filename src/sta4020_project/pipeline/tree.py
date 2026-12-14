"""Compatibility alias for the regression-tree branch's final pipeline."""
from .final import main, run_final
from ..shared.contracts import Paths


def run(tag: str) -> None:
    paths = Paths()
    run_final(paths.root, paths, tag)


if __name__ == "__main__":
    raise SystemExit(main())
