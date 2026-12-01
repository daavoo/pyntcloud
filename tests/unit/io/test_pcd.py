import numpy as np

from pyntcloud.io.pcd import build_dtype, read_pcd


def test_build_dtype_duplicate_multi_count_fields():
    """Regression test for https://github.com/daavoo/pyntcloud/issues/347."""
    metadata = {
        "fields": ["x", "y", "z", "_", "intensity", "ring", "_"],
        "count": [1, 1, 1, 4, 1, 1, 10],
        "type": ["F", "F", "F", "U", "F", "U", "U"],
        "size": [4, 4, 4, 1, 4, 2, 1],
    }
    dtype = build_dtype(metadata)
    assert dtype.names == (
        "x",
        "y",
        "z",
        "__0000",
        "__0001",
        "__0002",
        "__0003",
        "intensity",
        "ring",
        "__0004",
        "__0005",
        "__0006",
        "__0007",
        "__0008",
        "__0009",
        "__0010",
        "__0011",
        "__0012",
        "__0013",
    )


def test_build_dtype_duplicate_single_count_fields():
    metadata = {
        "fields": ["x", "y", "z", "_", "intensity", "_"],
        "count": [1, 1, 1, 1, 1, 1],
        "type": ["F", "F", "F", "U", "F", "U"],
        "size": [4, 4, 4, 1, 4, 1],
    }
    dtype = build_dtype(metadata)
    assert dtype.names == ("x", "y", "z", "_", "intensity", "__0000")
    assert len(set(dtype.names)) == len(dtype.names)


def test_read_pcd_duplicate_fields(tmp_path):
    pcd_file = tmp_path / "duplicate_fields.pcd"
    pcd_file.write_text(
        "\n".join(
            [
                "# .PCD v0.7 - Point Cloud Data file format",
                "VERSION 0.7",
                "FIELDS x y z _ intensity _",
                "SIZE 4 4 4 1 4 1",
                "TYPE F F F U F U",
                "COUNT 1 1 1 2 1 3",
                "WIDTH 2",
                "HEIGHT 1",
                "VIEWPOINT 0 0 0 1 0 0 0",
                "POINTS 2",
                "DATA ascii",
                "1.0 2.0 3.0 0 0 0.5 0 0 0",
                "4.0 5.0 6.0 0 0 0.9 0 0 0",
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    data = read_pcd(str(pcd_file))
    df = data["points"]
    assert len(df) == 2
    assert list(df.columns) == [
        "x",
        "y",
        "z",
        "__0000",
        "__0001",
        "intensity",
        "__0002",
        "__0003",
        "__0004",
    ]
    assert np.allclose(df["x"].to_numpy(), [1.0, 4.0])
    assert np.allclose(df["intensity"].to_numpy(), [0.5, 0.9])
