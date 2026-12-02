from app.services.parser import chunk_text, structure_resume


def test_structure_and_chunk():
    text = """张三
张三@example.com
13800138000
5年Java开发经验，熟悉 Spring Boot、MySQL、Redis。本科。
"""
    data = structure_resume(text)
    assert data["email"] == "张三@example.com" or "example.com" in (data["email"] or "")
    assert data["phone"] == "13800138000"
    assert data["years_experience"] is not None
    assert "Java" in data["skills"] or "Spring" in data["skills"]
    chunks = chunk_text(text, chunk_size=40, overlap=5)
    assert len(chunks) >= 1
