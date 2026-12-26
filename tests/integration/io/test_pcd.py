import struct

import numpy as np
import pytest

from pyntcloud import PyntCloud


def write_cloud(tmp_path, rgb_type, encoding, count, payload):
    path = tmp_path / "scan.pcd"
    header = (
        "VERSION .7\n"
        "FIELDS x y z rgb descriptor\n"
        "SIZE 4 4 4 4 2\n"
        f"TYPE F F F {rgb_type} U\n"
        "COUNT 1 1 1 1 2\n"
        f"WIDTH {count}\nHEIGHT 1\nPOINTS {count}\n"
        f"DATA {encoding}\n"
    )
    path.write_bytes(header.encode("ascii") + payload)
    return path


@pytest.mark.parametrize("rgb_type", ["F", "U", "I"])
def test_binary_packed_colors(tmp_path, rgb_type):
    # Same four bytes for every type, including a NaN payload as float32.
    payload = struct.pack("=fffIHH", 1, 2, 3, 0xFFCC6601, 4, 5)
    payload += struct.pack("=fffIHH", 6, 7, 8, 0x00123456, 9, 10)
    path = write_cloud(tmp_path, rgb_type, "binary", 2, payload + b"padding")
    points = PyntCloud.from_file(str(path)).points
    np.testing.assert_array_equal(points[["x", "y", "z"]], [[1, 2, 3], [6, 7, 8]])
    channels = points[["red", "green", "blue"]]
    np.testing.assert_array_equal(channels, [[204, 102, 1], [18, 52, 86]])
    assert (channels.dtypes == np.uint8).all()
    assert "rgb" not in points
    np.testing.assert_array_equal(points.descriptor_0001, [5, 10])


@pytest.mark.parametrize("rgb_type", ["F", "U"])
def test_single_ascii_color(tmp_path, rgb_type):
    bits = 0x3F800001
    color = struct.unpack("=f", struct.pack("=I", bits))[0] if rgb_type == "F" else bits
    payload = f"1 2 3 {color} 4 5\n".encode("ascii")
    path = write_cloud(tmp_path, rgb_type, "ascii", 1, payload)
    points = PyntCloud.from_file(str(path)).points
    np.testing.assert_array_equal(points[["red", "green", "blue"]], [[128, 0, 1]])


def test_truncated_binary_record(tmp_path):
    payload = struct.pack("=fffIHH", 1, 2, 3, 0, 4, 5)
    path = write_cloud(tmp_path, "U", "binary", 2, payload)
    with pytest.raises(ValueError, match="PCD"):
        PyntCloud.from_file(str(path))


def test_ascii_integer_color_is_not_a_float_bit_pattern(tmp_path):
    payload = b"1 2 3 1193046 4 5\n6 7 8 4294967295 9 10\n"
    path = write_cloud(tmp_path, "U", "ascii", 2, payload)
    points = PyntCloud.from_file(str(path)).points
    np.testing.assert_array_equal(
        points[["red", "green", "blue"]], [[18, 52, 86], [255, 255, 255]]
    )
