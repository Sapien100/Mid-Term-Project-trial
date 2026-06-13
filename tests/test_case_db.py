import os
import pytest
from moffit.custody.case_db import CaseManager

def test_case_manager(tmp_path):
    db_path = tmp_path / "test.db"
    manager = CaseManager(str(db_path))

    # Test create_case
    case = manager.create_case("Test Case", "Test Description", "Test Investigator")
    assert case.name == "Test Case"
    assert case.description == "Test Description"
    assert case.investigator == "Test Investigator"
    assert case.status == "open"
    assert case.id is not None

    # Test list_cases
    cases = manager.list_cases()
    assert len(cases) == 1
    assert cases[0].id == case.id

    # Test add_evidence
    evidence_file = tmp_path / "evidence.txt"
    evidence_content = b"test evidence content"
    evidence_file.write_bytes(evidence_content)

    evidence = manager.add_evidence(case.id, str(evidence_file), "Test notes")
    assert evidence.filename == "evidence.txt"
    assert evidence.notes == "Test notes"
    assert evidence.file_size == len(evidence_content)
    # Check hashes (pre-computed values for "test evidence content")
    assert evidence.md5_hash == "68ada6919525b830442df3de3316bb15"
    assert evidence.sha256_hash == "d960609511962d52cd97168d8f128849f532f33b86da2e4804b1a8385630f689"

    # Test add_finding
    finding = manager.add_finding(
        case.id,
        "Test Finding",
        "high",
        "Test Finding Description",
        ["acc1", "acc2"],
        1,
        2,
        0.95
    )
    assert finding.finding_type == "Test Finding"
    assert finding.severity == "high"
    assert finding.description == "Test Finding Description"
    assert finding.account_ids == ["acc1", "acc2"]
    assert finding.step_start == 1
    assert finding.step_end == 2
    assert finding.confidence == 0.95

    manager.add_finding(
        case.id,
        "Another Finding",
        "low",
        "Desc",
        [],
        3,
        4,
        0.8
    )

    # Test get_findings
    findings = manager.get_findings(case.id)
    assert len(findings) == 2

    # Test get_case_summary
    summary = manager.get_case_summary(case.id)
    assert summary["case"].id == case.id
    assert summary["evidence_count"] == 1
    assert summary["findings_count"] == 2
    assert summary["findings_by_severity"]["high"] == 1
    assert summary["findings_by_severity"]["low"] == 1
    assert summary["findings_by_severity"]["medium"] == 0
