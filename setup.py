"""Package metadata for AVA-ARCH."""

from pathlib import Path

from setuptools import find_packages, setup

root = Path(__file__).parent
setup(
    name="ava-arch",
    version="0.1.0",
    description="Structural analysis of writing systems",
    long_description=(root / "README.md").read_text(encoding="utf-8"),
    long_description_content_type="text/markdown",
    packages=find_packages(exclude=("tests", "tests.*")),
    python_requires=">=3.10,<3.13",
    install_requires=(root / "requirements.txt").read_text(encoding="utf-8").splitlines(),
    license="MIT",
)
