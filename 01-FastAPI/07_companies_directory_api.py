from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

app = FastAPI(title="Companies Directory API", version="1.0.0")


class CompanyBase(BaseModel):
    name: str = Field(min_length=2)
    address: str
    zip: str
    country: str
    employeeCount: int = Field(ge=1)
    industry: str
    marketCap: int = Field(ge=0)
    domain: str
    logo: str
    ceoName: str


class Company(CompanyBase):
    id: int


companies_db: dict[int, Company] = {
    1: Company(
        id=1,
        name="ABC Corporation",
        address="123 Main St",
        zip="12345",
        country="USA",
        employeeCount=100,
        industry="Technology",
        marketCap=1000000000,
        domain="abccorp.com",
        logo="https://example.com/logo1.png",
        ceoName="John Smith",
    ),
    2: Company(
        id=2,
        name="XYZ Corp",
        address="456 Park Ave",
        zip="67890",
        country="Canada",
        employeeCount=500,
        industry="Finance",
        marketCap=500000000,
        domain="xyzcorp.ca",
        logo="https://example.com/logo2.png",
        ceoName="Jane Doe",
    ),
    3: Company(
        id=3,
        name="Acme Inc.",
        address="789 Broadway",
        zip="54321",
        country="UK",
        employeeCount=50,
        industry="Retail",
        marketCap=25000000,
        domain="acmeinc.co.uk",
        logo="https://example.com/logo3.png",
        ceoName="Michael Johnson",
    ),
    4: Company(
        id=4,
        name="Tech Solutions Ltd.",
        address="101 Tech Blvd",
        zip="13579",
        country="Australia",
        employeeCount=200,
        industry="Technology",
        marketCap=800000000,
        domain="techsolutions.com.au",
        logo="https://example.com/logo4.png",
        ceoName="Emily Brown",
    ),
    5: Company(
        id=5,
        name="Global Manufacturing",
        address="222 Industrial Rd",
        zip="56789",
        country="USA",
        employeeCount=1000,
        industry="Manufacturing",
        marketCap=1500000000,
        domain="globalmfg.com",
        logo="https://example.com/logo5.png",
        ceoName="Robert White",
    ),
    6: Company(
        id=6,
        name="Food Delights",
        address="333 Culinary Ave",
        zip="24680",
        country="Canada",
        employeeCount=80,
        industry="Food",
        marketCap=30000000,
        domain="fooddelights.ca",
        logo="https://example.com/logo6.png",
        ceoName="Sarah Lee",
    ),
    7: Company(
        id=7,
        name="Financial Strategies",
        address="444 Wealth St",
        zip="97531",
        country="UK",
        employeeCount=150,
        industry="Finance",
        marketCap=700000000,
        domain="financialstrategies.co.uk",
        logo="https://example.com/logo7.png",
        ceoName="James Anderson",
    ),
    8: Company(
        id=8,
        name="EcoTech Solutions",
        address="555 Green Rd",
        zip="54321",
        country="Australia",
        employeeCount=300,
        industry="Environment",
        marketCap=600000000,
        domain="ecotechsolutions.com.au",
        logo="https://example.com/logo8.png",
        ceoName="Sophia Davis",
    ),
    9: Company(
        id=9,
        name="Fashion Trends Inc.",
        address="666 Style Ave",
        zip="13579",
        country="USA",
        employeeCount=75,
        industry="Fashion",
        marketCap=35000000,
        domain="fashiontrends.com",
        logo="https://example.com/logo9.png",
        ceoName="William Johnson",
    ),
    10: Company(
        id=10,
        name="Healthcare Solutions",
        address="777 Wellness Rd",
        zip="24680",
        country="Canada",
        employeeCount=400,
        industry="Healthcare",
        marketCap=900000000,
        domain="healthcaresolutions.ca",
        logo="https://example.com/logo10.png",
        ceoName="Olivia Martin",
    ),
}
next_id = 11


@app.get("/", tags=["Health"])
def root() -> dict:
    return {"service": "Companies Directory API", "total_companies": len(companies_db)}


@app.get("/companies", response_model=list[Company], tags=["Companies"])
def list_companies(
    industry: str | None = Query(default=None, description="Filter by industry (e.g., Technology)"),
    country: str | None = Query(default=None, description="Filter by country (e.g., USA)"),
) -> list[Company]:
    results = list(companies_db.values())
    if industry:
        results = [c for c in results if c.industry.lower() == industry.lower()]
    if country:
        results = [c for c in results if c.country.lower() == country.lower()]
    return results


@app.get("/companies/{company_id}", response_model=Company, tags=["Companies"])
def get_company(company_id: int) -> Company:
    if company_id not in companies_db:
        raise HTTPException(status_code=404, detail=f"Company #{company_id} not found")
    return companies_db[company_id]


@app.post("/companies", response_model=Company, status_code=201, tags=["Companies"])
def create_company(payload: CompanyBase) -> Company:
    global next_id
    new_company = Company(id=next_id, **payload.model_dump())
    companies_db[next_id] = new_company
    next_id += 1
    return new_company


@app.put("/companies/{company_id}", response_model=Company, tags=["Companies"])
def update_company(company_id: int, payload: CompanyBase) -> Company:
    if company_id not in companies_db:
        raise HTTPException(status_code=404, detail=f"Company #{company_id} not found")
    updated = Company(id=company_id, **payload.model_dump())
    companies_db[company_id] = updated
    return updated


@app.delete("/companies/{company_id}", tags=["Companies"])
def delete_company(company_id: int) -> dict:
    if company_id not in companies_db:
        raise HTTPException(status_code=404, detail=f"Company #{company_id} not found")
    deleted = companies_db.pop(company_id)
    return {"message": f"Deleted '{deleted.name}'"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8001)