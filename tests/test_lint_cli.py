"""검사한 파일 수와 종료 코드를 실제 명령으로 확인한다."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


LINTER = Path(__file__).resolve().parents[1] / "scripts" / "lint.py"


class LintCliTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "ok.md").write_text("파일을 읽었다.\n", encoding="utf-8")
        (self.root / "bad.md").write_text("항목은 3~5개다.\n", encoding="utf-8")

    def lint(self, *args, script=LINTER):
        return subprocess.run([sys.executable, str(script), *args], cwd=self.root,
                              capture_output=True, text=True)

    def test_success_and_violation(self):
        self.assertEqual(self.lint("ok.md").returncode, 0)
        result = self.lint("**/*.md")
        self.assertEqual(result.returncode, 1)
        self.assertIn("bad.md:1\t8.1", result.stdout)
        self.assertIn("2개 파일, 위반 1건", result.stderr)

    def test_fenced_code_is_not_checked_as_prose(self):
        for fence in ("~~~", "```"):
            with self.subTest(fence=fence):
                (self.root / "example.md").write_text(
                    f"{fence}python\n값은 3~5개다.\n{fence}\n\n값은 3~5개다.\n",
                    encoding="utf-8",
                )
                result = self.lint("example.md", "--surface", "문서")
                self.assertEqual(result.returncode, 1)
                self.assertEqual([hit.split("\t")[:2] for hit in result.stdout.splitlines()],
                                 [["example.md:5", "8.1"]])

    def test_fence_ignores_other_shorter_and_nonclosing_markers(self):
        for mark, other in (("~", "`"), ("`", "~")):
            with self.subTest(mark=mark):
                (self.root / "example.md").write_text(
                    f"  {mark * 4}text\n"
                    f"{other * 4}\n"
                    f"{mark * 3}\n"
                    f"{mark * 4}text\n"
                    "값은 3~5개다.\n"
                    f" {mark * 5} \t\n"
                    "값은 3~5개다.\n",
                    encoding="utf-8",
                )
                result = self.lint("example.md")
                self.assertEqual(result.returncode, 1)
                self.assertEqual([hit.split("\t")[:2] for hit in result.stdout.splitlines()],
                                 [["example.md:7", "8.1"]])

    def test_fenced_paragraphs_are_not_checked_after_a_blank_line(self):
        paragraph = " ".join(f"값은 {n}개다." for n in range(1, 8))
        for fence in ("~~~", "```"):
            with self.subTest(fence=fence):
                (self.root / "example.md").write_text(
                    f"{fence}text\n예시\n\n{paragraph}\n{fence}\n\n파일을 읽었다.\n",
                    encoding="utf-8",
                )
                result = self.lint("example.md")
                self.assertEqual(result.returncode, 0, result.stdout)
                self.assertEqual(result.stdout, "")

                with (self.root / "example.md").open("a", encoding="utf-8") as document:
                    document.write(f"\n{paragraph}\n")
                result = self.lint("example.md")
                self.assertEqual(result.returncode, 1)
                self.assertEqual([hit.split("\t")[:2] for hit in result.stdout.splitlines()],
                                 [["example.md", "4.7"]])

    def test_missing_file_or_unmatched_pattern_is_an_input_error(self):
        for path in ("missing.md", "none/**/*.md", "."):
            with self.subTest(path=path):
                result = self.lint(path)
                self.assertEqual(result.returncode, 2)
                self.assertIn(path, result.stderr)
                self.assertNotIn("위반 0건", result.stderr)

    def test_brackets_in_a_file_name_are_literal(self):
        (self.root / "bad.md").rename(self.root / "[초안] 문서.md")
        result = self.lint("[초안] 문서.md")
        self.assertEqual(result.returncode, 1)
        self.assertIn("[초안] 문서.md:1\t8.1", result.stdout)

    def test_input_error_takes_priority_but_valid_files_are_checked(self):
        result = self.lint("missing.md", "bad.md")
        self.assertEqual(result.returncode, 2)
        self.assertIn("bad.md:1\t8.1", result.stdout)
        self.assertIn("1개 파일, 위반 1건", result.stderr)

    def test_missing_dictionary_never_disables_vocabulary_silently(self):
        result = self.lint("ok.md", "--dictionary", "missing.md")
        self.assertEqual(result.returncode, 2)
        self.assertIn("missing.md", result.stderr)

        # 사전 없이 검사기만 복사한 설치본을 재현한다.
        script = self.root / "scripts" / "lint.py"
        script.parent.mkdir()
        shutil.copyfile(LINTER, script)
        result = self.lint("ok.md", script=script)
        self.assertEqual(result.returncode, 2)
        self.assertIn("dictionary.md", result.stderr)
        self.assertEqual(self.lint("ok.md", "--no-vocab", script=script).returncode, 0)

    def test_invalid_utf8_reports_the_file_without_a_traceback(self):
        (self.root / "broken.md").write_bytes(b"\xff")
        for args in (("broken.md",), ("ok.md", "--dictionary", "broken.md")):
            with self.subTest(args=args):
                result = self.lint(*args)
                self.assertEqual(result.returncode, 2)
                self.assertIn("broken.md", result.stderr)
                self.assertNotIn("Traceback", result.stderr)
