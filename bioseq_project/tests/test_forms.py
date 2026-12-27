"""Testai: forma sugeneruojama iš aprašo ir tikrina sekas pagal tipą."""

from django.test import TestCase

from toolkit.forms import ToolForm
from toolkit.registry import get_tool


class GeneratedFormTests(TestCase):
    def test_fields_match_tool_inputs(self):
        tool = get_tool("needleman-wunsch")
        form = ToolForm(tool)
        self.assertEqual(list(form.fields), [i["name"] for i in tool.inputs])
        self.assertEqual(form.fields["gap"].initial, -2)

    def test_sequence_checked_against_selected_type(self):
        tool = get_tool("basic-analysis")
        form = ToolForm(tool, {"sequence_type": "DNA", "sequence": "ACGU"})
        self.assertFalse(form.is_valid())
        self.assertIn("sequence", form.errors)

        form = ToolForm(tool, {"sequence_type": "RNA", "sequence": "acg u"})
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["sequence"], "ACGU")

    def test_text_pattern(self):
        form = ToolForm(get_tool("alphafold-db"), {"uniprot_id": "ne geras!"})
        self.assertFalse(form.is_valid())
