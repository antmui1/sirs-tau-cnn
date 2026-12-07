import torch

from sirs_tau.model import CNN, LightnessAttention


def test_attention_is_finite_and_independent_of_batch():
    image = torch.linspace(-0.5, 0.5, 16).view(1, 1, 4, 4)
    pair = torch.cat((image, torch.full_like(image, 1.0)))
    output = LightnessAttention()(pair)
    torch.testing.assert_close(output[:1], LightnessAttention()(image))
    assert output[1].eq(0).all()


def test_checkpoint_layout_and_binary_output():
    model = CNN().eval()
    assert model.state_dict()["conv5.0.weight"].shape == (1024, 464, 1, 1)
    with torch.inference_mode():
        result = model(torch.zeros(1, 1, 256, 256))
    assert result.shape == (1, 2)
    assert torch.isfinite(result).all()
