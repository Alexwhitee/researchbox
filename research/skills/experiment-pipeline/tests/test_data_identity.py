import pytest

from scenario import Project, write
from workflow_data import SMALL, dataset, independent
from workflow_state import artifact, verification_hash


def test_stream_across_threshold_bom_escapes_and_string_spaces(tmp_path):
    path = tmp_path / "data.json"

    def inspect(content):
        path.write_bytes(content)
        return dataset(tmp_path, artifact(tmp_path, path.name))[0]

    original = br'["a b","c\" d", 1]'
    small = inspect(original)
    assert small["compact"] != inspect(original.replace(b"a b", b"ab"))["compact"]
    padding = b" " * (1048576 - original.index(b"\\") - 1)
    large = inspect(padding + original + b" " * SMALL)
    assert large["compact"] == small["compact"] == inspect(b"\xef\xbb\xbf" + original)["compact"]
    assert "canonical" not in large


@pytest.mark.parametrize("name,content", [
    ("data.json", '[{"unit_id":"a"},{"unit_id":" a"}]'),
    ("data.json", '[{"unit_id":"a"},{}]'),
    ("data.csv", "unit_id\na\na\n"),
    ("data.csv", "unit_id,value\n,1\n"),
])
def test_bad_embedded_ids(tmp_path, name, content):
    (tmp_path / name).write_text(content)
    with pytest.raises(ValueError, match="unit_id"):
        dataset(tmp_path, artifact(tmp_path, name))


def test_large_array_and_cross_round_overlap(tmp_path):
    data = tmp_path / "data.json"
    data.write_text(" " * SMALL + '[{"unit_id":"a"},{"unit_id":"b"}]')
    ref = artifact(tmp_path, data.name)
    previous = dict(round=1, data=ref)
    with pytest.raises(ValueError, match="overlap"):
        independent(tmp_path, [previous], {"raw": "other"}, {"b", "c"}, verification_hash())
    data.write_text(" " * SMALL + '[{"unit_id":"a"},{"unit_id":"a"}]')
    with pytest.raises(ValueError, match="duplicate"):
        dataset(tmp_path, artifact(tmp_path, data.name))


def test_key_order_and_mismatched_units(tmp_path):
    write(tmp_path / "a.json", [dict(unit_id="a", val=2)])
    write(tmp_path / "b.json", [dict(val=2, unit_id="a")])
    a = artifact(tmp_path, "a.json")
    b = artifact(tmp_path, "b.json")
    assert dataset(tmp_path, a)[0]["canonical"] == dataset(tmp_path, b)[0]["canonical"]
    (tmp_path / "units.csv").write_text("unit_id\nb\n")
    with pytest.raises(ValueError, match="differs"):
        dataset(tmp_path, b, artifact(tmp_path, "units.csv"))


def test_large_copy_cannot_be_approved(tmp_path):
    p = Project(tmp_path, mode="auto")
    p.prepare()
    p.trial()
    (tmp_path / "test.json").write_text("[2,4]" + " " * SMALL)
    with pytest.raises(ValueError, match="independent"):
        p.event("batch", **p.spec(2))


def test_prior_ids_survive_replacing_selection_path(tmp_path):
    from workflow_data import freeze_selection
    from workflow_state import digest
    write(tmp_path / "val.json", [{"unit_id": "old"}])
    prior = dict(data=artifact(tmp_path, "val.json"), data_identity={"canonical": digest([{"unit_id": "old"}])},
                 selection=freeze_selection(tmp_path, "B1", {"old"}))
    write(tmp_path / "val.json", [{"unit_id": "fresh"}])
    with pytest.raises(ValueError, match="overlap"):
        independent(tmp_path, [prior], {"raw": "new"}, {"old", "z"}, verification_hash())
    assert independent(tmp_path, [prior], {"raw": "new"}, {"other"}, verification_hash())
    (tmp_path / prior["selection"]["path"]).write_text("")
    with pytest.raises(ValueError, match="changed input"):
        independent(tmp_path, [prior], {"raw": "new"}, {"old"}, verification_hash())
