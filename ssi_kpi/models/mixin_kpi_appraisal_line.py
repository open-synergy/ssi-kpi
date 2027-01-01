# Copyright 2025 OpenSynergy Indonesia
# Copyright 2025 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import api, fields, models
from odoo.osv import expression


class MixinKpiAppraisalLine(models.AbstractModel):
    """
    Abstract base for one appraiser's rating of a single KPI line.
    Mirrors the line's target/limits as related fields and lets the
    appraiser fill in ``realization`` for that KPI item.
    """

    _name = "mixin.kpi_appraisal_line"
    _description = "Abstract Class for KPI Apprasial Line"

    kpi_appraisal_id = fields.Many2one(
        string="# KPI Apprasial",
        comodel_name="mixin.kpi_appraisal",
        required=True,
        ondelete="cascade",
    )
    kpi_line_id = fields.Many2one(
        string="# KPI Line",
        comodel_name="mixin.kpi_line",
    )
    kpi_item_id = fields.Many2one(
        string="Item",
        related="kpi_line_id.kpi_item_id",
    )
    weight = fields.Float(
        string="Weight(%)",
        related="kpi_line_id.weight",
    )
    target = fields.Float(
        string="Target",
        related="kpi_line_id.target",
    )
    score_method = fields.Selection(
        string="Score Method",
        related="kpi_line_id.score_method",
    )
    use_score_limit = fields.Boolean(
        string="Use Score Limit",
        related="kpi_line_id.use_score_limit",
    )
    min_score_limit = fields.Float(
        string="Min. Score Limit",
        related="kpi_line_id.min_score_limit",
    )
    max_score_limit = fields.Float(
        string="Max. Score Limit",
        related="kpi_line_id.max_score_limit",
    )
    use_realization_limit = fields.Boolean(
        string="Use Realization Limit",
        related="kpi_line_id.use_realization_limit",
    )
    min_realization_limit = fields.Float(
        string="Min. Realization Limit",
        related="kpi_line_id.min_realization_limit",
    )
    max_realization_limit = fields.Float(
        string="Max. Realization Limit",
        related="kpi_line_id.max_realization_limit",
    )
    realization = fields.Float(
        string="Realization",
        required=True,
        default=0.0,
        readonly=True,
        states={
            "draft": [
                ("readonly", False),
            ],
        },
    )
    state = fields.Selection(
        string="State",
        related="kpi_appraisal_id.state",
    )

    def name_get(self):
        """Build the display name from the appraisal and the KPI item.

        :return: list of ``(id, "<document> - <item>")`` tuples
        """
        result = []
        for record in self:
            name = "%s - %s" % (
                record.kpi_appraisal_id.name or "/",
                record.kpi_item_id.name or "",
            )
            result.append((record.id, name))
        return result

    @api.model
    def _name_search(
        self, name, args=None, operator="ilike", limit=100, name_get_uid=None
    ):
        """Search by appraisal name or KPI item name.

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
            ("kpi_appraisal_id.name", operator, name),
            ("kpi_line_id.kpi_item_id.name", operator, name),
        ]
        domain = expression.AND([domain, args or []])
        return self._search(domain, limit=limit, access_rights_uid=name_get_uid)

    def _check_realization_limit(self):
        """Check whether ``realization`` breaches the line's limits.

        :return: ``True`` when ``use_realization_limit`` is set and
            ``realization`` falls outside
            ``[min_realization_limit, max_realization_limit]``
        """
        self.ensure_one()
        check = False
        if self.use_realization_limit:
            if (
                self.realization < self.min_realization_limit
                or self.realization > self.max_realization_limit
            ):
                check = True
        return check
