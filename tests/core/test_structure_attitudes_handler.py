"""Tests for the structural attitudes CSV export."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock

from sec_interp.core.domain import StructureMeasurement
from sec_interp.core.services.export.handlers.structures import (
    _export_structural_attitudes,
)
from tests.base_test import BaseTestCase


class TestStructuralAttitudesHandler(BaseTestCase):
    """The attitudes CSV carries dip_dir/dip/strike plus provenance."""

    def test_writes_attitudes_header_and_rows(self) -> None:
        csv_exporter = MagicMock()
        csv_exporter.export.return_value = True
        msg: list[str] = []
        data = [
            StructureMeasurement(
                distance=50.0,
                elevation=150.0,
                apparent_dip=12.0,
                original_dip=22.0,
                original_strike=345.0,
                attributes={"UNIDAD": "Ka"},
                dip_dir=255.0,
                source_point=(469281.5, 2523050.6),
            )
        ]

        _export_structural_attitudes(Path(self.output_dir), data, csv_exporter, msg, "secc1", None)

        payload = csv_exporter.export.call_args.args[1]
        self.assertEqual(
            payload["headers"][:8],
            ["dip_dir", "dip", "strike", "app_dip", "dist", "elev", "x", "y"],
        )
        self.assertEqual(
            payload["rows"][0][:8],
            [255.0, 22.0, 345.0, 12.0, 50.0, 150.0, 469281.5, 2523050.6],
        )
        self.assertIn("UNIDAD", payload["headers"])
        self.assertEqual(payload["rows"][0][8], "Ka")
        self.assertEqual(len(msg), 1)
