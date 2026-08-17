from app.application.ports import CompanySearchGateway


class SearchCompanies:
    def __init__(self, gateway: CompanySearchGateway) -> None:
        self.gateway = gateway

    async def execute(self, query: str) -> list[dict]:
        normalized = query.strip()
        if len(normalized) < 1:
            return []
        return [item.to_dict() for item in await self.gateway.search_companies(normalized)]
