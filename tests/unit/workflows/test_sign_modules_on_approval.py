from __future__ import annotations

from pathlib import Path


WORKFLOWS = Path(__file__).resolve().parents[3] / ".github" / "workflows"


def test_main_promotion_has_no_legacy_review_writer() -> None:
    assert not (WORKFLOWS / "sign-modules-on-approval.yml").exists()
    for name in ("sign-modules", "publish-modules", "module-signing-key-preflight"):
        source = (WORKFLOWS / f"{name}.yml").read_text(encoding="utf-8")
        assert "secrets.SPECFACT_MODULE_PRIVATE_SIGN_KEY" not in source
