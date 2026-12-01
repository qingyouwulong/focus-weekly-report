"""应用配置：所有可变参数都从环境变量读，方便 Docker 部署与本地调试切换。"""
import os

# 版本号会出现在 /api/health 里，方便演示时确认部署的是哪一版
APP_VERSION = "0.1.0"

# SQLite 文件路径。容器内用 /app/data/app.db，通过 docker volume 挂到宿主机
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data/app.db")

# JWT 签名密钥：生产环境必须换成随机长字符串，泄漏等于所有人都能伪造登录
SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-me-in-env")
JWT_ALGORITHM = "HS256"
# token 有效期（分钟），7 天
TOKEN_EXPIRE_MINUTES = int(os.getenv("TOKEN_EXPIRE_MINUTES", "10080"))

# 大模型配置：密钥只存在后端环境变量里，前端永远拿不到（R6 硬指标）
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "")
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "")
LLM_TIMEOUT_SECONDS = int(os.getenv("LLM_TIMEOUT_SECONDS", "20"))
