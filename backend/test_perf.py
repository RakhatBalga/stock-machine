import asyncio
from app.infrastructure.persistence.database import session_factory
from app.intelligence.application.use_cases.views import GetPerformance
from app.intelligence.infrastructure.repositories.snapshots import SqlAlchemySignalSnapshotRepository
from app.intelligence.infrastructure.data_sources.finscope import FinScopeResearchDataSource

async def main():
    async with session_factory() as session:
        r = SqlAlchemySignalSnapshotRepository(session)
        d = FinScopeResearchDataSource('test')
        p = GetPerformance(r, d)
        print(await p.execute(limit=10))

if __name__ == '__main__':
    asyncio.run(main())
