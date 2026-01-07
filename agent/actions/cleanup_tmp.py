from __future__ import annotations

import os
import time
from typing import Optional

from agent.actions.base import Action
from agent.models import CheckResult, Status


class CleanupTmpAction(Action):
    """Deletes old files in a directory (demo-safe self-healing).

    Config:
      check: check name to target (e.g., disk check)
      dir: directory to clean (default /tmp)
      older_than_seconds: delete files older than this
      max_delete: max files to delete per run
    """

    def applies_to(self, result: CheckResult) -> bool:
        target = str(self.config.get("check", ""))
        return result.name == target and result.status in (Status.WARN, Status.FAIL)

    def run(self, result: CheckResult) -> Optional[str]:
        directory = str(self.config.get("dir", "/tmp"))
        older_than = float(self.config.get("older_than_seconds", 3600))
        max_delete = int(self.config.get("max_delete", 50))

        now = float(os.path.getmtime(directory)) if os.path.exists(directory) else 0.0  # unused but safe

        deleted = 0
        if not os.path.isdir(directory):
            return None

        for root, _, files in os.walk(directory):
            for fn in files:
                path = os.path.join(root, fn)
                try:
                    st = os.stat(path)
                    age = time.time() - st.st_mtime
                    if age >= older_than:
                        os.remove(path)
                        deleted += 1
                        if deleted >= max_delete:
                            break
                except Exception:
                    continue
            if deleted >= max_delete:
                break

        if deleted:
            return f"deleted {deleted} old files in {directory}"
        return None
