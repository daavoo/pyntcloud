import numpy as np
import pandas as pd
import pytest

from pyntcloud import PyntCloud


@pytest.mark.usefixtures("simple_pyntcloud")
def test_r_neighbors_inhomogeneous(simple_pyntcloud):
    """Regression test for https://github.com/daavoo/pyntcloud/issues/344."""
    kdtree_id = simple_pyntcloud.add_structure("kdtree")
    neighbors = simple_pyntcloud.get_neighbors(r=0.2, kdtree=kdtree_id)

    assert neighbors.shape == (len(simple_pyntcloud.xyz),)
    assert neighbors.dtype == object
    assert neighbors[0] == [0, 1]
    assert neighbors[1] == [0, 1, 2]
    assert neighbors[3] == [3]


def test_r_neighbors_uniform_counts():
    cloud = PyntCloud(
        pd.DataFrame(
            data=np.array([[0.0, 0.0, 0.0], [10.0, 0.0, 0.0]], dtype=np.float32),
            columns=["x", "y", "z"],
        )
    )
    kdtree_id = cloud.add_structure("kdtree")
    neighbors = cloud.get_neighbors(r=1.0, kdtree=kdtree_id)

    assert neighbors.shape == (2,)
    assert neighbors.dtype == object
    assert neighbors[0] == [0]
    assert neighbors[1] == [1]
