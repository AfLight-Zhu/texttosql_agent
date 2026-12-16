"""离线单元测试：不依赖 Docker / MySQL / Qdrant / Elasticsearch / LLM。

运行方式（仓库根目录）：
    python -m unittest discover -s data-agent/tests -v
"""

from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_AGENT = REPO_ROOT / "data-agent"
if str(DATA_AGENT) not in sys.path:
    sys.path.insert(0, str(DATA_AGENT))


class DocumentationTests(unittest.TestCase):
    """验证展示性文档的关键章节确实存在。"""

    def test_readme_has_required_sections(self) -> None:
        readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        for heading in ("## ✅ 测试", "## 🎬 演示材料", "## 🙏 致谢", "## 📄 许可证"):
            self.assertIn(heading, readme)

    def test_license_is_mit(self) -> None:
        license_text = (REPO_ROOT / "LICENSE").read_text(encoding="utf-8")
        self.assertIn("MIT License", license_text)
        self.assertIn("Copyright (c) 2026 ZGH", license_text)

    def test_architecture_has_two_mermaid_diagrams(self) -> None:
        doc = (REPO_ROOT / "docs" / "ARCHITECTURE.md").read_text(encoding="utf-8")
        self.assertGreaterEqual(doc.count("```mermaid"), 2)
        for node in ("generate_sql", "validate_sql", "correct_sql", "execute_sql"):
            self.assertIn(node, doc)

    def test_demo_doc_marks_screenshots_as_pending(self) -> None:
        demo = (REPO_ROOT / "docs" / "demo" / "README.md").read_text(encoding="utf-8")
        self.assertIn("截图待补", demo)
        self.assertIn("curl -N", demo)


class ConfigTemplateTests(unittest.TestCase):
    """确保对外提供的配置模板不含真实密钥。"""

    def test_example_config_has_no_real_secrets(self) -> None:
        text = (DATA_AGENT / "conf" / "app_config.example.yaml").read_text(
            encoding="utf-8"
        )
        self.assertIsNone(re.search(r"sk-[A-Za-z0-9]{16,}", text))
        password_lines = [
            line.strip()
            for line in text.splitlines()
            if line.strip().startswith("password:")
        ]
        self.assertTrue(password_lines)
        for line in password_lines:
            self.assertIn("REPLACE_WITH_", line)
        self.assertIn("REPLACE_WITH_YOUR_LLM_API_KEY", text)
        for section in (
            "db_meta:",
            "db_dw:",
            "qdrant:",
            "embedding:",
            "es:",
            "llm:",
            "upload:",
        ):
            self.assertIn(section, text)


class PromptLoaderTests(unittest.TestCase):
    """直接测试不依赖任何外部服务的纯逻辑函数。"""

    def test_load_prompt_returns_expected_placeholders(self) -> None:
        from app.prompt.prompt_loader import load_prompt

        template = load_prompt("generate_sql")
        for token in (
            "{query}",
            "{table_infos}",
            "{metric_infos}",
            "{date_info}",
            "{db_info}",
        ):
            self.assertIn(token, template)

    def test_load_prompt_missing_file_raises(self) -> None:
        from app.prompt.prompt_loader import load_prompt

        with self.assertRaises(FileNotFoundError):
            load_prompt("definitely_missing_prompt_for_test")


class AgentDefinitionTests(unittest.TestCase):
    """对图与状态的源码定义做静态校验，避免导入重量级依赖。"""

    def test_state_defines_pipeline_fields(self) -> None:
        state = (DATA_AGENT / "app" / "agent" / "state.py").read_text(
            encoding="utf-8"
        )
        for field in (
            "query:",
            "keywords:",
            "retrieved_columns:",
            "retrieved_values:",
            "retrieved_metrics:",
            "table_infos:",
            "metric_infos:",
            "date_info:",
            "db_info:",
            "sql:",
            "error:",
        ):
            self.assertIn(field, state)

    def test_graph_wires_twelve_nodes(self) -> None:
        graph = (DATA_AGENT / "app" / "agent" / "graph.py").read_text(
            encoding="utf-8"
        )
        nodes = re.findall(r'add_node\("([a-z_]+)"', graph)
        self.assertEqual(len(nodes), 12)
        for expected in (
            "extract_keywords",
            "recall_column",
            "recall_value",
            "recall_metric",
            "merge_retrieved_info",
            "filter_table",
            "filter_metric",
            "add_extra_context",
            "generate_sql",
            "validate_sql",
            "correct_sql",
            "execute_sql",
        ):
            self.assertIn(expected, nodes)


if __name__ == "__main__":
    unittest.main()
