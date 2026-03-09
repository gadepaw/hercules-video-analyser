import xml.etree.ElementTree as ET

def parse_xml(xml_path: str) -> dict:
    tree = ET.parse(xml_path)
    root = tree.getroot()
    testsuite = root.find("testsuite")
    failures = int(testsuite.get("failures", 0))
    passed = failures == 0
    failure_message = None
    testcase = testsuite.find("testcase")
    if testcase is not None:
        failure = testcase.find("failure")
        if failure is not None:
            failure_message = failure.get("message", "")
    return {
        "passed": passed,
        "failure_message": failure_message,
    }

def get_junit_score(xml_result: dict) -> float:
    return 1.0 if xml_result["passed"] else 0.0
