"""Where the app finds its files. In Docker, environment variables point elsewhere."""

import os
from pathlib import Path

APP = Path(__file__).resolve().parent.parent
# Inside the workspace, the app sits at workflow/7-serve/output/app. In the container it
# sits at /srv/app, with no workspace around it, so WORKFLOW is None there.
WORKFLOW = APP.parents[2] if len(APP.parents) > 2 and APP.parents[2].name == "workflow" else None


def setting(name, *inside_workspace):
    """An environment variable, or the usual place in the workspace, or None if neither exists."""
    if name in os.environ:
        return Path(os.environ[name])
    return WORKFLOW.joinpath(*inside_workspace) if WORKFLOW else None


PACKAGE = setting("QP_PACKAGE", "6-final-test", "output", "package")
DATA = Path(os.environ.get("QP_DATA", APP / "data"))
RAW = setting("QP_RAW", "2-understand-data", "output", "data", "raw")
TRAINING_TABLE = setting("QP_TRAINING_TABLE", "4-build-data", "output", "data", "develop.csv")
BAD_RECORDS = APP / "bad_records"
