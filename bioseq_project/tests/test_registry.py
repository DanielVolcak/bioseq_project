"""Testai: įrankių aprašų (tool.yaml) nuskaitymas ir patikra."""

from django.test import SimpleTestCase

from toolkit.registry import ToolConfigError, load_tools, parse_tool


class RegistryTests(SimpleTestCase):
    def test_all_tool_files_are_valid(self):
        tools = load_tools()
        for tool_id in ["basic-analysis", "needleman-wunsch", "reverse-complement",
                        "mafft", "msa-profile", "hmmbuild", "hmmsearch", "alphafold-db"]:
            self.assertIn(tool_id, tools)

    def test_missing_entry_point_is_error(self):
        with self.assertRaises(ToolConfigError):
            parse_tool({"id": "x", "type": "python"})

    def test_unknown_input_type_is_error(self):
        with self.assertRaises(ToolConfigError):
            parse_tool({"id": "x", "type": "python", "entry_point": "a.b",
                        "inputs": [{"name": "q", "type": "spalva"}]})

    def test_dataset_input_requires_format(self):
        with self.assertRaises(ToolConfigError):
            parse_tool({"id": "x", "type": "command", "command": ["echo"],
                        "inputs": [{"name": "f", "type": "dataset"}]})

    def test_stdout_must_point_to_output(self):
        with self.assertRaises(ToolConfigError):
            parse_tool({"id": "x", "type": "command", "command": ["echo"], "stdout_to": "nera"})
