"""Build a Workshop ZIP with the same checks as the portable skill."""
from pathlib import Path
import runpy
import sys


if __name__ == "__main__":
    scripts = Path(__file__).resolve().parent / "skills" / "aura-workshop-plugin" / "scripts"
    sys.path.insert(0, str(scripts))
    sys.argv.insert(1, "--pack")
    runpy.run_path(str(scripts / "validate_plugin.py"), run_name="__main__")
