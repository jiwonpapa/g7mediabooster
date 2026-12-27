"""Prevent Rust 1.96 post-strip from breaking host proc-macro dylibs."""

import pathlib
import platform
import subprocess
import tempfile
import tomllib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class HostMacroProfileTest(unittest.TestCase):
    def test_host_profiles_do_not_post_strip(self):
        profiles = tomllib.loads((ROOT / "Cargo.toml").read_text())["profile"]
        for profile in ("dev", "test"):
            self.assertFalse(profiles[profile]["package"]["*"]["debug"])
            self.assertEqual(profiles[profile]["package"]["*"]["strip"], "none")
        self.assertEqual(profiles["release"]["build-override"]["strip"], "none")
        self.assertEqual(profiles["release"]["strip"], "debuginfo")

    @unittest.skipUnless(platform.system() == "Darwin", "Mach-O loader is macOS-only")
    def test_native_proc_macro_compiles_and_loads(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            source = root / "macro.rs"
            source.write_text(
                "extern crate proc_macro; use proc_macro::{TokenStream,TokenTree,Literal};"
                "#[proc_macro] pub fn answer(_:TokenStream)->TokenStream {"
                "TokenTree::Literal(Literal::u8_unsuffixed(42)).into()}"
            )
            consumer = root / "consumer.rs"
            consumer.write_text(
                "extern crate loader_smoke; fn main(){assert_eq!(loader_smoke::answer!(),42);}"
            )
            library = root / "libloader_smoke.dylib"
            commands = [
                [
                    "rustc",
                    "--crate-name",
                    "loader_smoke",
                    "--crate-type",
                    "proc-macro",
                    "--edition",
                    "2024",
                    "-C",
                    "strip=none",
                    str(source),
                    "-o",
                    str(library),
                ],
                [
                    "rustc",
                    "--edition",
                    "2024",
                    str(consumer),
                    "--extern",
                    f"loader_smoke={library}",
                    "-o",
                    str(root / "consumer"),
                ],
                [str(root / "consumer")],
            ]
            for command in commands:
                subprocess.run(command, cwd=ROOT, check=True, timeout=60)
