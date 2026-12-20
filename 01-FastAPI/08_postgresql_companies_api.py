import os
from collections.abc import Generator
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import BigInteger, Integer, String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://postgres:postgres@localhost:5432/companies_db",
)

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


class CompanyORM(Base):
    __tablename__ = "companies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    address: Mapped[str] = mapped_column(String(200), nullable=False)
    zip: Mapped[str] = mapped_column(String(20), nullable=False)
    country: Mapped[str] = mapped_column(String(80), index=True, nullable=False)
    employee_count: Mapped[int] = mapped_column(Integer, nullable=False)
    industry: Mapped[str] = mapped_column(String(80), index=True, nullable=False)
    market_cap: Mapped[int] = mapped_column(BigInteger, nullable=False)
    domain: Mapped[str] = mapped_column(String(120), nullable=False)
    logo: Mapped[str] = mapped_column(String(255), nullable=False)
    ceo_name: Mapped[str] = mapped_column(String(120), nullable=False)


class CompanyCreate(BaseModel):
    name: str = Field(min_length=2)
    address: str
    zip: str
    country: str
    employee_count: int = Field(ge=1)
    industry: str
    market_cap: int = Field(ge=0)
    domain: str
    logo: str
    ceo_name: str


class CompanyRead(CompanyCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def seed_initial_data(db: Session) -> None:
    if db.scalar(select(CompanyORM.id).limit(1)) is not None:
        return
    initial_companies = [
        CompanyORM(
            name="ABC Corporation",
            address="123 Main St",
            zip="12345",
            country="USA",
            employee_count=100,
            industry="Technology",
            market_cap=1000000000,
            domain="abccorp.com",
            logo="https://example.com",
            ceo_name="John Smith",
        ),
        CompanyORM(
            name="XYZ Corp",
            address="456 Park Ave",
            zip="67890",
            country="Canada",
            employee_count=500,
            industry="Finance",
            market_cap=500000000,
            domain="xyzcorp.ca",
            logo="https://example.com",
            ceo_name="Jane Doe",
        ),
    ]
    db.add_all(initial_companies)
    db.commit()


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_initial_data(db)
    yield


app = FastAPI(title="Companies PostgreSQL API", version="1.0.0", lifespan=lifespan)


@app.get("/", tags=["Health"])
def health_check() -> dict:
    return {"service": "Companies PostgreSQL API", "status": "ok"}


@app.get("/companies", response_model=list[CompanyRead], tags=["Companies"])
def list_companies(
    industry: str | None = Query(default=None),
    country: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[CompanyORM]:
    stmt = select(CompanyORM)
    if industry:
        stmt = stmt.where(CompanyORM.industry.ilike(industry))
    if country:
        stmt = stmt.where(CompanyORM.country.ilike(country))
    return list(db.scalars(stmt.order_by(CompanyORM.id)).all())


@app.get("/companies/{company_id}", response_model=CompanyRead, tags=["Companies"])
def get_company(company_id: int, db: Session = Depends(get_db)) -> CompanyORM:
    company = db.get(CompanyORM, company_id)
    if not company:
        raise HTTPException(status_code=404, detail=f"Company #{company_id} not found")
    return company


@app.post("/companies", response_model=CompanyRead, status_code=201, tags=["Companies"])
def create_company(payload: CompanyCreate, db: Session = Depends(get_db)) -> CompanyORM:
    company = CompanyORM(**payload.model_dump())
    db.add(company)
    db.commit()
    db.refresh(company)
    return company


@app.put("/companies/{company_id}", response_model=CompanyRead, tags=["Companies"])
def update_company(
    company_id: int,
    payload: CompanyCreate,
    db: Session = Depends(get_db),
) -> CompanyORM:
    company = db.get(CompanyORM, company_id)
    if not company:
        raise HTTPException(status_code=404, detail=f"Company #{company_id} not found")
    for field, value in payload.model_dump().items():
        setattr(company, field, value)
    db.commit()
    db.refresh(company)
    return company


@app.delete("/companies/{company_id}", tags=["Companies"])
def delete_company(company_id: int, db: Session = Depends(get_db)) -> dict:
    company = db.get(CompanyORM, company_id)
    if not company:
        raise HTTPException(status_code=404, detail=f"Company #{company_id} not found")
    name = company.name
    db.delete(company)
    db.commit()
    return {"message": f"Deleted '{name}'"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8002)
