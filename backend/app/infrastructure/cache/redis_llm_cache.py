import hashlib
import json
from typing import Optional
from redis.asyncio import Redis

from app.intelligence.domain.management import ManagementAnalysis

class RedisLLMCache:
    def __init__(self, redis_url: str):
        self.redis = Redis.from_url(redis_url)
        self.ttl = 60 * 60 * 24 * 30  # 30 days

    def _hash(self, current_text: str, previous_text: str | None) -> str:
        content = current_text + (previous_text or "")
        return hashlib.sha256(content.encode("utf-8")).hexdigest()

    async def get(self, current_text: str, previous_text: str | None, model_version: str) -> Optional[ManagementAnalysis]:
        key = f"llm_cache:{model_version}:{self._hash(current_text, previous_text)}"
        data = await self.redis.get(key)
        if data:
            return ManagementAnalysis.model_validate_json(data)
        return None

    async def set(self, current_text: str, previous_text: str | None, model_version: str, analysis: ManagementAnalysis):
        key = f"llm_cache:{model_version}:{self._hash(current_text, previous_text)}"
        await self.redis.set(key, analysis.model_dump_json(), ex=self.ttl)
