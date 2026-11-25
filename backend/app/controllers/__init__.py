from app.controllers.auth_controller import router as auth_router
from app.controllers.rbac_controller import router as rbac_router
from app.controllers.video_controller import router as video_router
from app.controllers.youtube_controller import router as youtube_router
from app.controllers.cctv_controller import router as cctv_router
from app.controllers.network_controller import router as network_router
from app.controllers.home_controller import router as home_router
from app.controllers.clip_job_controller import router as clip_router
from app.controllers.user_controller import router as user_router

__all__ = [
    "auth_router",
    "rbac_router",
    "video_router",
    "youtube_router",
    "cctv_router",
    "network_router",
    "home_router",
    "clip_router",
    "user_router"
]

