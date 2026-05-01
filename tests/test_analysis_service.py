from app.models.schemas import NoteItem
from app.services.analysis_service import analyze_notes


def test_analyze_notes_returns_expected_summary_and_ranking() -> None:
    notes = [
        NoteItem(
            title="学生党必看护肤清单",
            content="适合学生党的平价护肤推荐",
            likes=100,
            favorites=80,
            comments=30,
            tags=["护肤", "学生党"],
        ),
        NoteItem(
            title="租房避雷经验分享",
            content="第一次租房一定要注意这些坑",
            likes=50,
            favorites=40,
            comments=10,
            tags=["租房", "避雷"],
        ),
    ]

    result = analyze_notes(notes)

    assert result.total_count == 2
    assert result.top_notes[0].title == "学生党必看护肤清单"
    assert "护肤" in result.top_tags
    assert any("高频标题关键词" in point for point in result.insight_points)
    assert "共分析 2 条内容" in result.summary
