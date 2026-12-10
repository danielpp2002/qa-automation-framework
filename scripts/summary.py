"""Convierte el reporte JUnit en un resumen Markdown para GitHub Actions."""
import sys
import xml.etree.ElementTree as ET


def main(path: str) -> None:
    root = ET.parse(path).getroot()
    suite = root if root.tag == "testsuite" else root.find("testsuite")
    total = int(suite.get("tests", 0))
    failures = int(suite.get("failures", 0)) + int(suite.get("errors", 0))
    skipped = int(suite.get("skipped", 0))
    passed = total - failures - skipped
    icon = "✅" if failures == 0 else "❌"
    print(f"## {icon} Resultados de QA Automation\n")
    print("| Total | Exitosas | Fallidas | Omitidas | Duración |")
    print("|---|---|---|---|---|")
    print(f"| {total} | {passed} | {failures} | {skipped} | {float(suite.get('time', 0)):.1f} s |")
    failed = [tc for tc in suite.iter("testcase") if tc.find("failure") is not None or tc.find("error") is not None]
    if failed:
        print("\n### Pruebas fallidas\n")
        for tc in failed:
            print(f"- `{tc.get('classname')}::{tc.get('name')}`")


if __name__ == "__main__":
    main(sys.argv[1])
