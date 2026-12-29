from types import SimpleNamespace
from unittest.mock import Mock
import pytest
from app.llm import generate_answer

DOC=[{'id':'ORDER-1048','title':'Fictional order','body':'Order failed inventory reservation.'}]
def fake(output):
    api=Mock(return_value=SimpleNamespace(output_text=output))
    return SimpleNamespace(responses=SimpleNamespace(create=api))
def test_valid_source_citation():
    client=fake('The reservation failed [ORDER-1048].')
    assert 'failed' in generate_answer('Why?',DOC,client=client)
    assert client.responses.create.call_args.kwargs['store'] is False
def test_rejects_unsourced_answer():
    with pytest.raises(ValueError):generate_answer('Why?',DOC,client=fake('No sources needed.'))
def test_rejects_fake_source_id():
    with pytest.raises(ValueError):generate_answer('Why?',DOC,client=fake('Incorrect [ORDER-9999].'))





def test_rejects_empty_ai_answer():
    client = fake("   ")

    with pytest.raises(ValueError, match="Model returned no output"):
        generate_answer(
            "Why is this order on hold?",
            DOC,
            client=client
        )

