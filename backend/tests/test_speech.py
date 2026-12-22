import engagement as eng
from curriculum_tracker import analyze_speech_for_curriculum_adherence, generate_pie_chart


def test_keyword_matching_is_whole_word():
    assert eng.contains_keyword("What is a pointer", eng.question_keywords)
    assert not eng.contains_keyword("this thing", ["is"])
    assert eng.contains_keyword("OK, class started now", eng.start_keywords)
    assert eng.contains_keyword("I didn't understand that", eng.attentive_keywords)


def test_seven_second_threshold():
    assert eng.classify_response(3.2) == "HIGH"
    assert eng.classify_response(6.99) == "HIGH"
    assert eng.classify_response(7.0) == "LOW"
    assert eng.classify_response(eng.RESPONSE_TIMEOUT) == "LOW"


def test_engagement_plot(tmp_path):
    out = eng.plot_engagement_graph([2.0, 9.5, 4.0], ["HIGH", "LOW", "HIGH"], [2], 7,
                                    save_path=str(tmp_path / "e.png"), show=False)
    assert (tmp_path / "e.png").stat().st_size > 0 and out
    assert eng.plot_engagement_graph([], [], [], 7, show=False) is None


def test_curriculum_phrases():
    covered = analyze_speech_for_curriculum_adherence(
        "Today we use a for loop and a while loop, then return values from a function with parameters.")
    assert covered == ["for loop", "function", "parameters", "return", "while"]
    # "for" alone must not count as "for loop"; "string" inside "strings" doesn't either
    assert "for loop" not in analyze_speech_for_curriculum_adherence("thanks for coming, strings later")


def test_curriculum_chart_lists_pending(tmp_path):
    pending = generate_pie_chart(["int", "float"], save_path=str(tmp_path / "c.png"), show=False)
    assert (tmp_path / "c.png").exists()
    assert "Control Structures (All subtopics pending)" in pending
    assert any(p.startswith("Introduction to Datatypes:") for p in pending)
