import numpy as np
import pandas as pd
import pytest

from pyntcloud import PyntCloud
from pyntcloud.samplers import RandomMeshSampler


@pytest.mark.parametrize("n", [1, 5, 10, 50, 100])
@pytest.mark.usefixtures("diamond")
def test_RandomMeshSampler_n_argument(diamond, n):
    sampler = RandomMeshSampler(pyntcloud=diamond, n=n, rgb=True, normals=True)
    sampler.extract_info()

    sample = sampler.compute()
    assert len(sample) == n


@pytest.mark.parametrize(
    "rgb,normals", [(False, False), (True, False), (True, True), (False, True)]
)
@pytest.mark.usefixtures("diamond")
def test_RandomMeshSampler_rgb_normals_optional_arguments(diamond, rgb, normals):
    sampler = RandomMeshSampler(pyntcloud=diamond, n=10, rgb=rgb, normals=normals)
    sampler.extract_info()

    sample = sampler.compute()
    for x in ["red", "green", "blue"]:
        assert (x in sample) == rgb

    for x in ["nx", "ny", "nz"]:
        assert (x in sample) == normals


@pytest.mark.parametrize("n", [1, 5, 10, 50, 100])
@pytest.mark.usefixtures("diamond")
def test_RandomMeshSampler_sampled_points_bounds(diamond, n):
    sampler = RandomMeshSampler(pyntcloud=diamond, n=n, rgb=True, normals=True)
    sampler.extract_info()

    sample = sampler.compute()
    assert all(sample[["x", "y", "z"]].values.max(0) <= diamond.xyz.max(0))
    assert all(sample[["x", "y", "z"]].values.min(0) >= diamond.xyz.min(0))


def test_RandomMeshSampler_points_are_uniform_over_the_triangle():
    np.random.seed(0)
    points = pd.DataFrame(
        {"x": [0, 1, 0], "y": [0, 0, 1], "z": [0, 0, 0]}, dtype="float32"
    )
    mesh = pd.DataFrame({"v1": [0], "v2": [1], "v3": [2]})
    sampler = RandomMeshSampler(pyntcloud=PyntCloud(points, mesh=mesh), n=100_000)
    sampler.extract_info()

    sample = sampler.compute()

    # uniform samples average to the centroid of the triangle
    np.testing.assert_allclose(sample.mean(), [1 / 3, 1 / 3, 0], atol=5e-3)
    assert (sample["x"] + sample["y"]).max() <= 1 + 1e-6
