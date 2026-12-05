from __future__ import annotations

import subprocess
from pathlib import Path

from ..clients.hr import HrClient
from ..clients.provider import ProviderClient


class StateManager:
    def __init__(self, root: str | Path):
        self.root = str(root)
        self.provider = ProviderClient()
        self.hr = HrClient()

    def _compose(self, *args: str) -> None:
        subprocess.run(["docker", "compose", *args], cwd=self.root, check=True,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

    def prepare(self, profile: str) -> None:
        if profile == "none" or profile == "scenario_managed" or profile == "trace_scoped":
            return
        if profile == "clean":
            self._compose("down", "-v")
            self._compose("up", "-d", "--build", "--wait")
            self._reset_services()
        elif profile == "provider_reset":
            self._require_ok(self.provider.reset(), "reset provider")
        elif profile == "hr_reset":
            self._require_ok(self.hr.reset(), "reset HR")
        else:
            raise RuntimeError(f"perfil não suportado: {profile}")

    def restore(self, profile: str) -> None:
        if profile == "clean":
            self._compose("down", "-v")
            self._compose("up", "-d", "--build", "--wait")
            self._reset_services()

    def _reset_services(self) -> None:
        self._require_ok(self.provider.reset(), "reset provider")
        self._require_ok(self.hr.reset(), "reset HR")

    @staticmethod
    def _require_ok(result, label: str) -> None:
        if result.error or result.status < 200 or result.status >= 300:
            raise RuntimeError(f"{label} falhou: {result.error or result.status}")
