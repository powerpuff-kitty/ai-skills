"""Checks for this small CSS fixture, not a general CSS parser or browser audit."""

import re
import unittest
from pathlib import Path


EXAMPLE = Path(__file__).resolve().parents[1] / "assets" / "action-example"


def declarations(css, selector):
    match = re.search(re.escape(selector) + r"\s*\{([^{}]*)\}", css)
    if not match:
        raise ValueError(f"missing fixture selector {selector}")
    return dict(re.findall(r"(--[\w-]+)\s*:\s*([^;]+);", match.group(1)))


def resolved(tokens, name, trail=()):
    if name in trail:
        raise ValueError(f"cyclic token alias: {' -> '.join((*trail, name))}")
    if name not in tokens:
        raise ValueError(f"undefined token {name}")
    value = tokens[name].strip()
    alias = re.fullmatch(r"var\((--[\w-]+)\)", value)
    return resolved(tokens, alias.group(1), (*trail, name)) if alias else value


def luminance(color):
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
        raise ValueError(f"fixture requires an opaque six-digit color: {color}")
    channels = [int(color[n:n + 2], 16) / 255 for n in (1, 3, 5)]
    linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in channels]
    return sum(weight * value for weight, value in zip((0.2126, 0.7152, 0.0722), linear))


def contrast(a, b):
    low, high = sorted((luminance(a), luminance(b)))
    return (high + 0.05) / (low + 0.05)


TEXT_PAIRS = (
    ("--text-default", "--surface-canvas"),
    ("--action-primary-text", "--action-primary-bg"),
    ("--action-primary-text", "--action-primary-hover-bg"),
    ("--action-danger-text", "--action-danger-bg"),
    ("--action-disabled-text", "--action-disabled-bg"),
    ("--status-info-text", "--surface-canvas"),
)


def check_theme(tokens):
    for name in tokens:
        resolved(tokens, name)
    for foreground, background in TEXT_PAIRS:
        ratio = contrast(resolved(tokens, foreground), resolved(tokens, background))
        if ratio < 4.5:
            raise ValueError(f"text contrast below project contract: {foreground}/{background} {ratio:.2f}")
    ratio = contrast(resolved(tokens, "--focus-ring"), resolved(tokens, "--surface-canvas"))
    if ratio < 3:
        raise ValueError("focus-ring/canvas contrast below fixture contract")
    # A primary-action color change must not change the independent status role.
    info_before = resolved(tokens, "--status-info-text")
    changed = dict(tokens, **{"--action-primary-bg": "#010203"})
    if resolved(changed, "--status-info-text") != info_before:
        raise ValueError("status role improperly depends on the action role")


class ActionExampleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.css = (EXAMPLE / "tokens.css").read_text()
        cls.light = declarations(cls.css, ":root")
        cls.dark = {**cls.light, **declarations(cls.css, '[data-theme="dark"]')}

    def test_theme_contracts(self):
        for theme, tokens in (("light", self.light), ("dark", self.dark)):
            with self.subTest(theme=theme):
                check_theme(tokens)

    def test_known_contrast_endpoints(self):
        self.assertAlmostEqual(contrast("#000000", "#ffffff"), 21)
        self.assertAlmostEqual(contrast("#174ea6", "#174ea6"), 1)

    def test_low_contrast_candidate_is_rejected(self):
        candidate = {**self.light, "--action-primary-text": "#174ea6"}
        with self.assertRaisesRegex(ValueError, "text contrast"):
            check_theme(candidate)

    def test_equal_values_do_not_justify_merging_roles(self):
        self.assertEqual(resolved(self.light, "--action-primary-bg"), resolved(self.light, "--status-info-text"))
        self.assertNotEqual(resolved(self.dark, "--action-primary-bg"), resolved(self.dark, "--status-info-text"))
        candidate = {**self.light, "--status-info-text": "var(--action-primary-bg)"}
        with self.assertRaisesRegex(ValueError, "status role"):
            check_theme(candidate)

    def test_undefined_alias_is_rejected(self):
        candidate = {**self.light, "--action-primary-bg": "var(--palette-missing)"}
        with self.assertRaisesRegex(ValueError, "undefined token"):
            check_theme(candidate)

    def test_cyclic_alias_is_rejected(self):
        candidate = {**self.light, "--action-primary-bg": "var(--action-primary-hover-bg)",
                     "--action-primary-hover-bg": "var(--action-primary-bg)"}
        with self.assertRaisesRegex(ValueError, "cyclic token"):
            check_theme(candidate)

    def test_component_styles_use_defined_semantic_tokens(self):
        css = (EXAMPLE / "components.css").read_text()
        names = re.findall(r"var\((--[\w-]+)\)", css)
        self.assertTrue(names)
        for name in names:
            with self.subTest(token=name):
                self.assertFalse(name.startswith("--palette-"), "consumer bypasses semantic roles")
                resolved(self.light, name)
                resolved(self.dark, name)


if __name__ == "__main__":
    unittest.main()
