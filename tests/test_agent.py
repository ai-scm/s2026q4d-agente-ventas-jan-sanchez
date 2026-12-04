import unittest

from app.agent import _parse_mcp_result, validate_readonly_sql


class ReadonlySqlTests(unittest.TestCase):
    def test_accepts_sales_select(self):
        sql = validate_readonly_sql(
            "SELECT producto, SUM(cantidad) AS total FROM ventas "
            "GROUP BY producto ORDER BY total DESC;"
        )
        self.assertTrue(sql.startswith("SELECT"))
        self.assertFalse(sql.endswith(";"))

    def test_rejects_write_and_other_tables(self):
        for sql in (
            "DELETE FROM ventas",
            "SELECT * FROM usuarios",
            "SELECT * FROM ventas; DROP TABLE ventas",
            "SELECT * FROM ventas -- comment",
        ):
            with self.subTest(sql=sql), self.assertRaises(ValueError):
                validate_readonly_sql(sql)


class McpResultTests(unittest.TestCase):
    def test_parses_json_rows(self):
        rows = _parse_mcp_result('[{"producto":"Mouse","total":15}]')
        self.assertEqual(rows, [{"producto": "Mouse", "total": 15}])

    def test_parses_mcp_text_content(self):
        rows = _parse_mcp_result(
            [{"type": "text", "text": '[{"vendedor":"Ana","total_ventas":100}]'}]
        )
        self.assertEqual(rows[0]["vendedor"], "Ana")


if __name__ == "__main__":
    unittest.main()
