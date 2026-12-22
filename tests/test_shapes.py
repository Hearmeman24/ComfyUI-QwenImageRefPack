import pytest

torch = pytest.importorskip("torch")

from qwen_refpack.nodes import MatchReferenceShapes
from qwen_refpack.refs import output_names


def match(**images):
    return dict(zip(output_names(), MatchReferenceShapes().match(**images)))


@pytest.mark.parametrize("height,width,expected", [
    (160, 90, (160, 160)),   # portrait onto square
    (90, 160, (160, 160)),   # landscape onto square
    (100, 100, (100, 100)),  # already the right shape
])
def test_pads_to_first_images_aspect_without_scaling(height, width, expected):
    image = torch.rand(1, height, width, 3)
    out = match(image_1=torch.zeros(1, 64, 64, 3), image_2=image)["image_2"]
    assert tuple(out.shape[1:3]) == expected
    top, left = (expected[0] - height) // 2, (expected[1] - width) // 2
    assert torch.equal(out[:, top:top + height, left:left + width], image)
    assert out.sum() == pytest.approx(float(image.sum()) + (expected[0] * expected[1] - height * width) * 3, rel=1e-4)


def test_non_square_target():
    out = match(image_1=torch.zeros(1, 900, 1600, 3), image_2=torch.zeros(1, 1000, 1000, 3))["image_2"]
    assert tuple(out.shape[1:3]) == (1000, 1778)


def test_first_image_and_empty_slots_pass_through():
    first = torch.rand(1, 20, 30, 3)
    out = match(image_1=first, image_3=torch.rand(1, 30, 30, 3))
    assert out["image_1"] is first
    assert out["image_2"] is None and out["image_10"] is None
    assert tuple(out["image_3"].shape[1:3]) == (30, 45)


def test_no_first_image_changes_nothing():
    second = torch.rand(1, 20, 30, 3)
    assert match(image_2=second)["image_2"] is second
