"""Testai: runner'is nežino konkrečių įrankių – viskas iš aprašo."""

import tempfile
from pathlib import Path

from django.test import SimpleTestCase

from toolkit.registry import get_tool, parse_tool
from toolkit.runner import ToolRunError, build_command, execute


class PythonRunnerTests(SimpleTestCase):
    def test_basic_analysis_via_runner(self):
        params = {"sequence": "ACGT", "sequence_type": "DNA"}
        result = execute(get_tool("basic-analysis"), params, tempfile.mkdtemp())
        self.assertEqual(result["length"], 4)
        self.assertEqual(result["gc_content"], 50.0)

    def test_needleman_wunsch_via_runner(self):
        params = {"sequence_1": "ACGT", "sequence_2": "ACT", "match": 1, "mismatch": -1, "gap": -2}
        result = execute(get_tool("needleman-wunsch"), params, tempfile.mkdtemp())
        self.assertEqual(result["alignment_score"], 1)

    def test_bad_entry_point(self):
        tool = parse_tool({"id": "x", "type": "python", "entry_point": "nera.tokio.modulio"})
        with self.assertRaises(ToolRunError):
            execute(tool, {}, tempfile.mkdtemp())


class CommandBuildTests(SimpleTestCase):
    def test_placeholders_are_replaced(self):
        tool = get_tool("hmmsearch")
        workdir = tempfile.mkdtemp()
        params = {"hmm": "/d/m.hmm", "sequences": "/d/s.fasta", "evalue": 0.01}
        argv, outs = build_command(tool, params, workdir)
        self.assertEqual(argv[0], "hmmsearch")
        self.assertIn("/d/m.hmm", argv)
        self.assertIn("0.01", argv)
        self.assertIn(str(Path(workdir) / "hits.tbl"), argv)

    def test_missing_program_gives_clear_error(self):
        tool = parse_tool({"id": "x", "type": "command", "command": ["programa-kurios-nera"]})
        with self.assertRaisesRegex(ToolRunError, "nerasta"):
            execute(tool, {}, tempfile.mkdtemp())

    def test_unknown_placeholder(self):
        tool = parse_tool({"id": "x", "type": "command", "command": ["echo", "{nera}"]})
        with self.assertRaises(ToolRunError):
            build_command(tool, {}, tempfile.mkdtemp())
