from dotenv import load_dotenv
load_dotenv(override=True)

import os
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

engine = create_engine(os.environ["DATABASE_URL"])
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


class Scan(Base):
    __tablename__ = "scans"
    id = Column(Integer, primary_key=True)
    image_url = Column(Text, nullable=False)
    status = Column(String(20), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    fields = relationship("ExtractedField", backref="scan", cascade="all, delete-orphan")
    violations = relationship("Violation", backref="scan", cascade="all, delete-orphan")


class ExtractedField(Base):
    __tablename__ = "extracted_fields"
    id = Column(Integer, primary_key=True)
    scan_id = Column(Integer, ForeignKey("scans.id"))
    field_name = Column(String(50))
    field_value = Column(Text)
    is_present = Column(Boolean, default=False)


class Violation(Base):
    __tablename__ = "violations"
    id = Column(Integer, primary_key=True)
    scan_id = Column(Integer, ForeignKey("scans.id"))
    missing_field = Column(String(50))
    notes = Column(Text)


def save_scan(db, image_url: str, status: str, extracted_fields: dict, missing_fields: list):
    scan = Scan(image_url=image_url, status=status)
    db.add(scan)
    db.flush()  # get scan.id before commit

    for name, value in extracted_fields.items():
        db.add(ExtractedField(scan_id=scan.id, field_name=name, field_value=str(value), is_present=True))

    for field in missing_fields:
        db.add(Violation(scan_id=scan.id, missing_field=field))

    db.commit()
    db.refresh(scan)
    return scan


def get_all_scans(db):
    return db.query(Scan).order_by(Scan.created_at.desc()).all()


def get_scan_by_id(db, scan_id: int):
    return db.query(Scan).filter(Scan.id == scan_id).first()