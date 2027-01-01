# Copyright 2027 OpenSynergy Indonesia
# Copyright 2027 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestKpiDisplayName(YamlTransactionCase):
    """Cover the display name, search and full read of KPI records."""

    def setUp(self):
        """Create a KPI template, a department KPI and an appraisal."""
        super().setUp()
        item = self.env["kpi_item"].create({"name": "Zeta Item", "code": "TDN1"})
        self.template = self.env["kpi_template"].create(
            {"name": "Omega Template", "code": "TDN1"}
        )
        self.template_line = self.env["kpi_template_line"].create(
            {
                "template_id": self.template.id,
                "kpi_item_id": item.id,
                "weight": 100.0,
                "target": 100.0,
            }
        )
        department = self.env["hr.department"].create({"name": "Sigma Dept"})
        self.kpi = self.env["kpi.department"].create(
            {
                "name": "KPI-DEPT-DN",
                "department_id": department.id,
                "date_start": "2026-01-01",
                "date_end": "2026-12-31",
                "line_ids": [
                    (
                        0,
                        0,
                        {
                            "kpi_item_id": item.id,
                            "weight": 100.0,
                            "target": 100.0,
                        },
                    )
                ],
            }
        )
        appraisal = self.env["kpi.department_appraisal"].create(
            {
                "name": "APPR-DEPT-DN",
                "kpi_id": self.kpi.id,
                "user_id": self.env.user.id,
            }
        )
        self.appraisal_line = self.env["kpi.department_appraisal_line"].create(
            {
                "kpi_appraisal_id": appraisal.id,
                "kpi_line_id": self.kpi.line_ids.id,
            }
        )
        employee = self.env["hr.employee"].create({"name": "Theta Employee"})
        self.kpi_employee = self.env["kpi.employee"].create(
            {
                "employee_id": employee.id,
                "date_start": "2026-01-01",
                "date_end": "2026-12-31",
            }
        )

    def _assert_name_and_search(self, record, document, expected):
        """Assert the display name and m2o search of ``record``.

        :param record: line record under test
        :param document: name of the document owning the line
        :param expected: expected ``name_get`` label
        """
        self.assertEqual(record.name_get(), [(record.id, expected)])
        model = self.env[record._name]
        for term in (document, "Zeta Item"):
            found = [res[0] for res in model.name_search(term)]
            self.assertIn(record.id, found)
        self.assertEqual(model.name_search("no-such-kpi-text"), [])

    def test_line_display_name_and_search(self):
        """Assert lines show and are searched by document and item.

        Pure Python, trigger P1 (L-01: YAML ``call`` discards the
        return value of ``name_get`` and ``name_search``).
        """
        self._assert_name_and_search(
            self.template_line, "Omega Template", "Omega Template - Zeta Item"
        )
        self._assert_name_and_search(
            self.kpi.line_ids, "KPI-DEPT-DN", "KPI-DEPT-DN - Zeta Item"
        )
        self._assert_name_and_search(
            self.appraisal_line, "APPR-DEPT-DN", "APPR-DEPT-DN - Zeta Item"
        )

    def test_kpi_full_read(self):
        """Assert ``read`` without field names works on KPI documents.

        Pure Python, trigger P1 (L-01: YAML ``call`` discards the
        return value of ``read``).
        """
        for record in (self.kpi, self.kpi_employee):
            values = record.read()[0]
            self.assertIn("open_ok", values)
