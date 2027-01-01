# Copyright 2025 OpenSynergy Indonesia
# Copyright 2025 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models
from odoo.osv import expression


class KpiTemplateLine(models.Model):
    """
    One KPI item configured on a ``kpi_template``. Cloned into a
    ``mixin.kpi_line`` record whenever the template is applied to a
    KPI document via ``action_populate_kpi``.
    """

    _name = "kpi_template_line"
    _description = "KPI Template Line"

    template_id = fields.Many2one(string="#Template", comodel_name="kpi_template")
    kpi_item_id = fields.Many2one(
        string="Item",
        comodel_name="kpi_item",
        required=True,
    )
    weight = fields.Float(
        string="Weight(%)",
        required=True,
    )
    target = fields.Float(
        string="Target",
        required=True,
    )
    realization_method = fields.Selection(
        string="Realization Methods",
        selection=[
            ("user", "User Appraisal"),
            ("python", "Python Code"),
        ],
        default="user",
        required=True,
    )
    use_realization_limit = fields.Boolean(
        string="Use Realization Limit",
    )
    min_realization_limit = fields.Float(
        string="Min. Realization Limit",
    )
    max_realization_limit = fields.Float(
        string="Max. Realization Limit",
        default=100.0,
    )
    score_method = fields.Selection(
        string="Scoring Methods",
        selection=[
            ("higher", "Higher is better"),
            ("lower", "Lower is better"),
            ("range", "Score Ranges"),
        ],
        default="higher",
        required=True,
    )
    use_score_limit = fields.Boolean(
        string="Use Score Limit",
    )
    min_score_limit = fields.Float(
        string="Min. Score Limit",
    )
    max_score_limit = fields.Float(
        string="Max. Score Limit",
        default=100.0,
    )
    score_range_ids = fields.One2many(
        string="Score Ranges",
        comodel_name="kpi_template_line_score_range",
        inverse_name="template_line_id",
    )
    python_code = fields.Text(
        string="Python Code",
        default="""# Available variables:
#  - env: Odoo Environment on which the action is triggered.
#  - document: record on which the action is triggered; may be void.
#  - result: Return result, the value is float.
result = 0.0""",
        copy=True,
    )

    def name_get(self):
        """Build the display name from the template and the KPI item.

        :return: list of ``(id, "<document> - <item>")`` tuples
        """
        result = []
        for record in self:
            name = "%s - %s" % (
                record.template_id.name or "/",
                record.kpi_item_id.name or "",
            )
            result.append((record.id, name))
        return result

    @api.model
    def _name_search(
        self, name, args=None, operator="ilike", limit=100, name_get_uid=None
    ):
        """Search by template name or KPI item name.

        An empty ``name`` or a negative operator falls back to the
        default implementation.

        :param name: text typed by the user
        :param args: extra search domain
        :param operator: comparison operator applied to ``name``
        :param limit: maximum number of ids to return
        :param name_get_uid: user used to check access rights
        :return: list of matching record ids
        """
        if not name or operator in expression.NEGATIVE_TERM_OPERATORS:
            return super()._name_search(
                name,
                args=args,
                operator=operator,
                limit=limit,
                name_get_uid=name_get_uid,
            )
        domain = [
            "|",
            ("template_id.name", operator, name),
            ("kpi_item_id.name", operator, name),
        ]
        domain = expression.AND([domain, args or []])
        return self._search(domain, limit=limit, access_rights_uid=name_get_uid)
