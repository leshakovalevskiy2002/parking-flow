import logging
from uuid import uuid4

from asyncpg import UniqueViolationError
from jwt import ExpiredSignatureError, InvalidTokenError
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError

from app.core.enums import UserStatus
from app.core.security import (
    DUMMY_HASH,
    TokenType,
    create_token,
    decode_token,
    get_password_hash,
    verify_password,
)
from app.domain.errors import (
    ExpiredTokenError,
    InactiveUserError,
    InvalidCredentialsError,
    TokenCompromiseError,
    TokenRevokedError,
    TokenValidationError,
    UserAlreadyExistsError,
)
from app.models.user import User
from app.schemas.auth import RefreshTokenData, TokenPair
from app.uow import UnitOfWork

logger = logging.getLogger(__name__)


class AuthService:
    def __init__(self, uow: UnitOfWork) -> None:
        self.uow = uow

    @staticmethod
    def _access_payload(user: User) -> dict:
        return {"sub": str(user.id), "role": user.role.value}

    @staticmethod
    def _refresh_payload(user: User, family_id: str, jti: str) -> dict:
        return {"sub": str(user.id), "family_id": family_id, "jti": jti}

    def _build_refresh_token(self, user: User, family_id: str, refresh_jti: str) -> tuple[str, int]:
        refresh_token = create_token(
            data=self._refresh_payload(user, family_id, refresh_jti),
            token_type=TokenType.REFRESH,
        )
        refresh_exp = int(decode_token(refresh_token, TokenType.REFRESH)["exp"])
        return refresh_token, refresh_exp

    def _build_access_token(self, user: User) -> str:
        return create_token(data=self._access_payload(user), token_type=TokenType.ACCESS)

    async def _issue_token_pair(self, user: User) -> TokenPair:
        family_id = str(uuid4())
        refresh_jti = str(uuid4())
        refresh_token, refresh_exp = self._build_refresh_token(user, family_id, refresh_jti)
        await self.uow.refresh_tokens.register_member(family_id, refresh_jti, refresh_exp)
        return TokenPair(access_token=self._build_access_token(user), refresh_token=refresh_token)

    async def register(self, email: str, password: str) -> User:
        hashed_password = get_password_hash(password)
        user = await self.uow.users.get_by_email(email)

        if user:
            raise UserAlreadyExistsError(email)

        try:
            return await self.uow.users.create_user(email, hashed_password)
        except IntegrityError as exc:
            if exc.orig is None:
                raise

            original_exception = exc.orig.__cause__

            if isinstance(original_exception, UniqueViolationError):
                raise UserAlreadyExistsError(email) from exc
            raise

    async def login(self, email: str, password: str) -> TokenPair:
        normalize_email = email.strip().lower()
        user = await self.uow.users.get_by_email(normalize_email)

        if not user:
            verify_password(password, DUMMY_HASH)
            raise InvalidCredentialsError()

        if not verify_password(password, user.hashed_password):
            raise InvalidCredentialsError()

        if user.status != UserStatus.ACTIVE:
            raise InactiveUserError()

        return await self._issue_token_pair(user)

    async def refresh(self, refresh_token: str) -> TokenPair:
        try:
            payload = decode_token(refresh_token, expected_type=TokenType.REFRESH)
        except ExpiredSignatureError as exc:
            raise ExpiredTokenError() from exc
        except InvalidTokenError as exc:
            raise TokenValidationError() from exc

        try:
            token_data = RefreshTokenData.model_validate(payload)
        except ValidationError as exc:
            raise TokenValidationError() from exc

        user = await self.uow.users.get_by_id(token_data.user_id)
        if user is None:
            raise TokenValidationError()

        if user.status != UserStatus.ACTIVE:
            raise InactiveUserError()

        family_id = str(token_data.family_id)
        jti = str(token_data.jti)
        old_exp = int(payload["exp"])
        new_jti = str(uuid4())
        refresh_token, new_exp = self._build_refresh_token(user, family_id, new_jti)

        status, revoked_members = await self.uow.refresh_tokens.rotate(
            old_jti=jti,
            family_id=family_id,
            new_jti=new_jti,
            old_exp=old_exp,
            new_exp=new_exp,
        )

        if status == "revoked":
            raise TokenRevokedError()

        if status == "compromised":
            logger.warning(
                "Token compromise detected: user_id=%s family_id=%s revoked_members=%d",
                user.id,
                family_id,
                revoked_members,
            )
            raise TokenCompromiseError()

        return TokenPair(access_token=self._build_access_token(user), refresh_token=refresh_token)

    async def logout(self, refresh_token: str) -> None:
        try:
            payload = decode_token(refresh_token, expected_type=TokenType.REFRESH)
        except ExpiredSignatureError as exc:
            raise ExpiredTokenError() from exc
        except InvalidTokenError as exc:
            raise TokenValidationError() from exc

        try:
            token_data = RefreshTokenData.model_validate(payload)
        except ValidationError as exc:
            raise TokenValidationError() from exc

        family_id = str(token_data.family_id)
        jti = str(token_data.jti)
        token_exp = int(payload["exp"])

        await self.uow.refresh_tokens.logout(
            family_id=family_id,
            jti=jti,
            old_exp=token_exp,
        )
