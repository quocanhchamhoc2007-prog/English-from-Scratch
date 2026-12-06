from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, ForbiddenError, UnauthorizedError, ValidationAppError
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    hash_token,
    validate_password_strength,
    verify_password,
)
from app.repositories.user_repo import UserRepository
from app.schemas.auth import (
    ChangePasswordRequest,
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UserOut,
)
from app.utils.timezone import utc_now_naive


class AuthService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = UserRepository(db)

    async def register(self, payload: RegisterRequest) -> TokenResponse:
        if payload.password != payload.confirm_password:
            raise ValidationAppError("Mật khẩu xác nhận không khớp.")

        validate_password_strength(payload.password)

        if await self.repo.get_by_username(payload.username):
            raise ConflictError("Username đã tồn tại. Vui lòng chọn tên khác.")
        if await self.repo.get_by_email(str(payload.email)):
            raise ConflictError("Email đã được đăng ký.")

        password_hash = hash_password(payload.password)
        user = await self.repo.create_user(
            username=payload.username,
            email=str(payload.email),
            password_hash=password_hash,
        )
        tokens = await self._issue_tokens(user)
        await self.db.commit()
        await self.db.refresh(user)
        return TokenResponse(
            access_token=tokens[0],
            refresh_token=tokens[1],
            user=UserOut.model_validate(user),
        )

    async def login(self, payload: LoginRequest) -> TokenResponse:
        user = await self.repo.get_by_identifier(payload.identifier)
        if not user or not verify_password(payload.password, user.password_hash):
            raise UnauthorizedError("Tên đăng nhập/Email hoặc mật khẩu không đúng.")
        if not user.is_active:
            raise ForbiddenError("Tài khoản đã bị khóa. Vui lòng liên hệ quản trị viên.")

        access_token, refresh_token = await self._issue_tokens(user)
        await self.db.commit()
        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            user=UserOut.model_validate(user),
        )

    async def refresh(self, raw_refresh_token: str) -> TokenResponse:
        payload = decode_token(raw_refresh_token, expected_type="refresh")
        token_hash = hash_token(raw_refresh_token)
        stored = await self.repo.get_refresh_token(token_hash)

        now = utc_now_naive()
        if not stored or stored.revoked_at is not None or stored.expires_at < now:
            raise UnauthorizedError("Refresh token đã hết hạn hoặc bị thu hồi.")

        user = await self.repo.get_by_id(int(payload["sub"]))
        if not user or not user.is_active:
            raise UnauthorizedError("Tài khoản không hợp lệ.")

        # Rotate refresh token safely
        stored.revoked_at = now
        access_token, new_refresh_token = await self._issue_tokens(user)
        await self.db.commit()
        return TokenResponse(
            access_token=access_token,
            refresh_token=new_refresh_token,
            user=UserOut.model_validate(user),
        )

    async def logout(self, user_id: int, raw_refresh_token: str | None = None) -> None:
        now = utc_now_naive()
        if raw_refresh_token:
            stored = await self.repo.get_refresh_token(hash_token(raw_refresh_token))
            if stored and stored.user_id == user_id and stored.revoked_at is None:
                stored.revoked_at = now
        else:
            await self.repo.revoke_all_user_tokens(user_id, now)
        await self.db.commit()

    async def change_password(self, user_id: int, payload: ChangePasswordRequest) -> None:
        if payload.new_password != payload.confirm_password:
            raise ValidationAppError("Mật khẩu mới và xác nhận không khớp.")
        validate_password_strength(payload.new_password)

        user = await self.repo.get_by_id(user_id)
        if not user or not verify_password(payload.current_password, user.password_hash):
            raise UnauthorizedError("Mật khẩu hiện tại không chính xác.")

        user.password_hash = hash_password(payload.new_password)
        await self.repo.revoke_all_user_tokens(user.id, utc_now_naive())
        await self.db.commit()

    async def _issue_tokens(self, user) -> tuple[str, str]:
        access = create_access_token(user.id, user.role)
        refresh, expires_at = create_refresh_token(user.id)
        await self.repo.save_refresh_token(user.id, hash_token(refresh), expires_at)
        return access, refresh
