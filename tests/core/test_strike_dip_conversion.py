"""Tests for strike/dip planar conversion helpers."""

from __future__ import annotations

from sec_interp.core.utils import (
    dip_direction_from_strike,
    parse_dip,
    parse_strike,
)
from tests.base_test import BaseTestCase


class TestStrikeDipConversion(BaseTestCase):
    """Dip-direction derivation and strike hardening."""

    def test_dip_direction_sw_quadrant(self) -> None:
        self.assertEqual(dip_direction_from_strike(345.0, "SW"), 255.0)

    def test_dip_direction_ne_quadrant(self) -> None:
        self.assertEqual(dip_direction_from_strike(345.0, "NE"), 75.0)

    def test_dip_direction_cardinal_centre_hint(self) -> None:
        # parse_dip("22 SW") returns the cardinal centre 225 for "SW".
        self.assertEqual(dip_direction_from_strike(345.0, 225.0), 255.0)

    def test_dip_direction_numeric(self) -> None:
        self.assertEqual(dip_direction_from_strike(345.0, 255.0), 255.0)

    def test_dip_direction_missing_inputs(self) -> None:
        self.assertIsNone(dip_direction_from_strike(None, "SW"))
        self.assertIsNone(dip_direction_from_strike(345.0, None))
        self.assertIsNone(dip_direction_from_strike("abc", "SW"))

    def test_canonical_chain(self) -> None:
        strike = parse_strike("N 15 W")
        dip, hint = parse_dip("22 SW")
        self.assertEqual(strike, 345.0)
        self.assertEqual(dip, 22.0)
        self.assertEqual(hint, 225.0)
        self.assertEqual(dip_direction_from_strike(strike, hint), 255.0)

    def test_parse_strike_truncated_quadrant(self) -> None:
        self.assertIsNone(parse_strike("N 15"))
        self.assertIsNone(parse_strike("N 15 X"))

    def test_parse_strike_replacement_char_degree(self) -> None:
        self.assertEqual(parse_strike("N 15\ufffd W"), 345.0)
