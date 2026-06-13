import datetime
import hashlib
import json
import os
import uuid
from typing import List

from sqlalchemy import Column, String, Integer, Float, DateTime, ForeignKey, create_engine
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
from sqlalchemy.types import TypeDecorator, VARCHAR

Base = declarative_base()

class UUID(TypeDecorator):
    """Platform-independent UUID type."""
    impl = VARCHAR
    cache_ok = True

    def load_dialect_impl(self, dialect):
        return dialect.type_descriptor(VARCHAR(36))

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        return str(value)

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        return uuid.UUID(value)

class JSONList(TypeDecorator):
    """JSON list type."""
    impl = VARCHAR
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        return json.dumps(value)

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        return json.loads(value)

class Case(Base):
    __tablename__ = 'cases'
    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    description = Column(String, nullable=False)
    investigator = Column(String, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.datetime.now(datetime.timezone.utc))
    status = Column(String, default="open")

    evidence = relationship("Evidence", back_populates="case", cascade="all, delete-orphan")
    findings = relationship("Finding", back_populates="case", cascade="all, delete-orphan")

class Evidence(Base):
    __tablename__ = 'evidence'
    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    case_id = Column(UUID, ForeignKey('cases.id'), nullable=False)
    filename = Column(String, nullable=False)
    sha256_hash = Column(String, nullable=False)
    md5_hash = Column(String, nullable=False)
    file_size = Column(Integer, nullable=False)
    acquired_at = Column(DateTime, default=lambda: datetime.datetime.now(datetime.timezone.utc))
    notes = Column(String, default="")

    case = relationship("Case", back_populates="evidence")

class Finding(Base):
    __tablename__ = 'findings'
    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    case_id = Column(UUID, ForeignKey('cases.id'), nullable=False)
    finding_type = Column(String, nullable=False)
    severity = Column(String, nullable=False)
    description = Column(String, nullable=False)
    account_ids = Column(JSONList, nullable=False)
    step_start = Column(Integer, nullable=False)
    step_end = Column(Integer, nullable=False)
    confidence = Column(Float, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.datetime.now(datetime.timezone.utc))

    case = relationship("Case", back_populates="findings")

class CaseManager:
    def __init__(self, db_path: str):
        self.engine = create_engine(f"sqlite:///{db_path}")
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)

    def create_case(self, name: str, description: str, investigator: str) -> Case:
        with self.Session() as session:
            case = Case(name=name, description=description, investigator=investigator)
            session.add(case)
            session.commit()
            session.refresh(case)
            return case

    def add_evidence(self, case_id: uuid.UUID, filepath: str, notes: str = "") -> Evidence:
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"File not found: {filepath}")

        file_size = os.path.getsize(filepath)
        filename = os.path.basename(filepath)

        sha256_hash = hashlib.sha256()
        md5_hash = hashlib.md5()

        with open(filepath, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                sha256_hash.update(chunk)
                md5_hash.update(chunk)

        with self.Session() as session:
            evidence = Evidence(
                case_id=case_id,
                filename=filename,
                sha256_hash=sha256_hash.hexdigest(),
                md5_hash=md5_hash.hexdigest(),
                file_size=file_size,
                notes=notes
            )
            session.add(evidence)
            session.commit()
            session.refresh(evidence)
            return evidence

    def add_finding(self, case_id: uuid.UUID, finding_type: str, severity: str, description: str,
                    account_ids: list, step_start: int, step_end: int, confidence: float) -> Finding:
        with self.Session() as session:
            finding = Finding(
                case_id=case_id,
                finding_type=finding_type,
                severity=severity,
                description=description,
                account_ids=account_ids,
                step_start=step_start,
                step_end=step_end,
                confidence=confidence
            )
            session.add(finding)
            session.commit()
            session.refresh(finding)
            return finding

    def get_case_summary(self, case_id: uuid.UUID) -> dict:
        with self.Session() as session:
            case = session.query(Case).filter(Case.id == case_id).first()
            if not case:
                raise ValueError("Case not found")

            evidence_count = session.query(Evidence).filter(Evidence.case_id == case_id).count()
            findings = session.query(Finding).filter(Finding.case_id == case_id).all()

            findings_by_severity = {"high": 0, "medium": 0, "low": 0}
            for finding in findings:
                if finding.severity in findings_by_severity:
                    findings_by_severity[finding.severity] += 1
                else:
                    findings_by_severity[finding.severity] = 1

            return {
                "case": case,
                "evidence_count": evidence_count,
                "findings_count": len(findings),
                "findings_by_severity": findings_by_severity
            }

    def list_cases(self) -> List[Case]:
        with self.Session() as session:
            return session.query(Case).all()

    def get_findings(self, case_id: uuid.UUID) -> List[Finding]:
        with self.Session() as session:
            return session.query(Finding).filter(Finding.case_id == case_id).all()
