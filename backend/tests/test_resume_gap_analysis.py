from app.schema.resume_gap import ResumeGapAnalysis


def test_resume_gap_schema_has_expected_fields():
    analysis = ResumeGapAnalysis(
        overall_match_score=78,
        matched_skills=["Python", "FastAPI"],
        missing_skills=["Kafka"],
        focus_areas=["Show API design ownership"],
        improvement_suggestions=["Add Kafka and Redis experience to your backend bullets."],
    )

    assert analysis.overall_match_score == 78
    assert analysis.matched_skills == ["Python", "FastAPI"]
    assert analysis.missing_skills == ["Kafka"]
    assert analysis.focus_areas == ["Show API design ownership"]
