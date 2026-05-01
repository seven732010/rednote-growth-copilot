from pathlib import Path
from typing import Optional

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "RedNote Growth Copilot"
    app_version: str = "0.1.0"
    debug: bool = False
    host: str = "127.0.0.1"
    port: int = 8000

    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    openai_temperature: float = 0.7
    openai_base_url: Optional[str] = None

    # 文生图模型
    image_model: str = "gpt-image-1"
    image_size: str = "1024x1024"
    image_output_dir: str = "data/output/images"

    static_dir: str = "static"
    sample_notes_path: str = "data/raw/sample_notes.json"
    xhs_state_file: str = "data/raw/xhs_state.json"
    xhs_cookies_file: str = "data/raw/xhs_cookies.json"
    crawler_headless: bool = False
    crawler_min_publish_days: int = Field(365, ge=1)

    # 飞书多维表格
    feishu_app_id: str = ""
    feishu_app_secret: str = ""
    feishu_app_token: str = ""
    feishu_table_id: str = ""           # 爬虫数据表
    feishu_publish_table_id: str = ""   # AI 生成笔记表

    # 小红书 MCP 服务地址
    xhs_mcp_url: str = "http://localhost:18060"
    # MCP 协议端点（Streamable HTTP）
    xhs_mcp_endpoint: str = "http://localhost:18060/mcp"
    # MCP 二进制路径（用于后端自动启动）
    xhs_mcp_binary: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @field_validator("debug", mode="before")
    @classmethod
    def normalize_debug(cls, value: object) -> object:
        if isinstance(value, str):
            normalized = value.strip().lower()
            if normalized in {"release", "prod", "production", "0", "false", "no"}:
                return False
            if normalized in {"debug", "dev", "development", "1", "true", "yes"}:
                return True
        return value

    @property
    def project_root(self) -> Path:
        return Path(__file__).resolve().parents[2]

    def resolve_path(self, value: str) -> Path:
        path = Path(value)
        if path.is_absolute():
            return path
        return self.project_root / path

    @property
    def static_path(self) -> Path:
        return self.resolve_path(self.static_dir)

    @property
    def image_output_path(self) -> Path:
        return self.resolve_path(self.image_output_dir)

    @property
    def sample_notes_file(self) -> Path:
        return self.resolve_path(self.sample_notes_path)

    @property
    def xhs_state_path(self) -> Path:
        return self.resolve_path(self.xhs_state_file)

    @property
    def xhs_cookies_path(self) -> Path:
        return self.resolve_path(self.xhs_cookies_file)


settings = Settings()
