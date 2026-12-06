from can_log import parse_line, filter_by_id

FS = [parse_line(x) for x in ["(1.0) can0 100#", "(1.1) can0 101#", "(1.2) can0 200#", "(1.3) can0 12345678#"]]

def test_exact():
    assert [f.can_id for f in filter_by_id(FS, [0x100])] == [0x100]
    assert [f.can_id for f in filter_by_id(FS, {0x12345678, 0x200})] == [0x200, 0x12345678]
    assert filter_by_id(FS, []) == []

def test_mask():
    assert [f.can_id for f in filter_by_id(FS, [0x100], mask=0x7F0)] == [0x100, 0x101]

def test_no_mutation():
    before = list(FS)
    filter_by_id(FS, [0x100])
    assert FS == before
