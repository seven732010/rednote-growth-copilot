import pytest

from app.models.schemas import ContentItem
from app.services.publish_service import build_mcp_tool_args, build_xhs_payload


def make_content() -> ContentItem:
    return ContentItem(
        title="这是一个超过二十个字的标题用于测试截断能力",
        body="正文内容",
        hashtags=["#护肤", "护肤", "#学生党", "学生党"],
        cta="欢迎收藏",
        image_suggestion="明亮的护肤桌面",
        content_type="分享",
    )


def test_build_payload_truncates_title_and_deduplicates_tags() -> None:
    content = make_content()

    payload = build_xhs_payload(content=content, image_paths=["C:/demo/1.png"])
    mcp_args = build_mcp_tool_args(content=content, image_paths=["C:/demo/1.png"])

    assert len(payload.Title) <= 20
    assert payload.Tags == ["护肤", "学生党"]
    assert mcp_args.tags == ["护肤", "学生党"]


def test_build_payload_requires_at_least_one_image() -> None:
    content = make_content()

    with pytest.raises(ValueError):
        build_xhs_payload(content=content, image_paths=[])
