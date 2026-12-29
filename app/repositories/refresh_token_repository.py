from datetime import UTC, datetime

from redis.asyncio import Redis
from redis.exceptions import RedisError

from app.config.redis_scripts import LOGOUT_LUA, ROTATE_REFRESH_LUA
from app.domain.errors import TokenStorageUnavailableError

REVOKED_JTI_KEY = "revoked:jti:{jti}"
REVOKED_JTI_PREFIX = "revoked:jti:"
TOKEN_FAMILY_KEY = "family:{family_id}"
REVOKED_FAMILY_KEY = "family:{family_id}:revoked"
TOMBSTONE_REASON_LOGOUT = "logout"
TOMBSTONE_REASON_COMPROMISE = "compromise"


class RefreshTokenRepository:
    def __init__(self, redis: Redis) -> None:
        self._redis = redis
        self._rotate = self._redis.register_script(ROTATE_REFRESH_LUA)
        self._logout = self._redis.register_script(LOGOUT_LUA)

    async def register_member(self, family_id: str, jti: str, exp: int) -> None:
        try:
            family_key = TOKEN_FAMILY_KEY.format(family_id=family_id)
            ttl = max(exp - int(datetime.now(tz=UTC).timestamp()), 1)
            async with self._redis.pipeline(transaction=True) as pipe:
                pipe.hset(family_key, jti, str(exp))
                pipe.expire(family_key, ttl)
                await pipe.execute()
        except RedisError as exc:
            raise TokenStorageUnavailableError() from exc

    async def rotate(
        self,
        *,
        old_jti: str,
        family_id: str,
        new_jti: str,
        old_exp: int,
        new_exp: int,
    ) -> tuple[str, int]:
        try:
            status, revoked_members = await self._rotate(
                keys=[
                    REVOKED_JTI_KEY.format(jti=old_jti),
                    TOKEN_FAMILY_KEY.format(family_id=family_id),
                    REVOKED_FAMILY_KEY.format(family_id=family_id),
                ],
                args=[
                    old_exp,
                    new_jti,
                    new_exp,
                    REVOKED_JTI_PREFIX,
                    TOMBSTONE_REASON_COMPROMISE,
                    TOMBSTONE_REASON_LOGOUT,
                ],
            )
        except RedisError as exc:
            raise TokenStorageUnavailableError() from exc

        return status, int(revoked_members)

    async def logout(self, *, family_id: str, jti: str, old_exp: int) -> None:
        try:
            await self._logout(
                keys=[
                    TOKEN_FAMILY_KEY.format(family_id=family_id),
                    REVOKED_FAMILY_KEY.format(family_id=family_id),
                ],
                args=[old_exp, REVOKED_JTI_PREFIX, jti, TOMBSTONE_REASON_LOGOUT],
            )
        except RedisError as exc:
            raise TokenStorageUnavailableError() from exc
