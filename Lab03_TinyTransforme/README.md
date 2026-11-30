# Lab 03 – Developing a Tiny Transformer Language Model

**Module:** PUSL 3205 – Large Language Models and Generative AI  
**Framework:** PyTorch  
**Environment:** Google Colab

## Project overview

This project implements a character-level autoregressive Transformer language model trained on a subset of TinyStories. It covers dataset exploration, tokenisation, next-token training, model evaluation, story generation, experimental comparison and checkpoint saving.

## Dataset

The [TinyStories dataset](https://huggingface.co/datasets/roneneldan/TinyStories) is loaded through Hugging Face Datasets. The notebook uses 5,000 training stories and 500 validation stories, selected after shuffling with seed 42. The character vocabulary is derived from the training text and contains 88 tokens, including an unknown-character token (`<UNK>`). Inputs and targets are offset by one character for next-token prediction.

## Model architecture and configuration

The model combines learned token and positional embeddings, masked multi-head self-attention, feed-forward layers, residual connections, layer normalisation, dropout and a linear vocabulary prediction layer.

| Setting | Baseline value |
|---|---:|
| Vocabulary size | 88 |
| Context length | 128 characters |
| Embedding dimension | 128 |
| Attention heads | 4 |
| Transformer layers | 2 |
| Batch size | 32 |
| Dropout | 0.1 |
| Learning rate | 0.0003 |
| Optimiser | AdamW |
| Weight decay | 0.01 |
| Gradient clipping norm | 1.0 |
| Loss function | Cross-entropy |
| Training epochs | 5 |

## Installation and execution

1. Open `Lab03_TinyTransformer.ipynb` in [Google Colab](https://colab.research.google.com/).
2. Select **Runtime → Change runtime type** and enable a GPU if available. The notebook also supports CPU execution, although training may take longer.
3. Run the notebook cells sequentially from the beginning. The first cell installs additional dependencies. For a local Python environment, the main dependencies can be installed with:

   ```bash
   pip install torch datasets transformers matplotlib pandas jupyter
   ```

4. Allow the dataset to download and the training runs to complete.
5. Inspect the loss curves, perplexity, generated stories and experimental comparison.
6. Verify that the checkpoint reload test returns `True`.
7. Download the generated files before disconnecting the Colab runtime.

An internet connection is required for the initial dataset download. Training times and numerical results may vary with hardware, library versions and random sampling.

## Experimental results

Three configurations were evaluated by changing model depth or training duration while retaining the other principal hyperparameters.

| Model | Layers | Epochs | Parameters | Training loss | Validation loss | Perplexity | Time (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 2 | 5 | 435,800 | 1.4335 | 1.3029 | 3.6799 | 43.82 |
| Deeper Transformer | 4 | 5 | 832,344 | 1.2805 | 1.1764 | 3.2426 | 70.29 |
| Longer Training | 2 | 10 | 435,800 | 1.2696 | 1.1649 | 3.2055 | 86.89 |

The longer-training configuration achieved the lowest final validation loss and perplexity, reducing them by approximately 10.59% and 12.89% respectively relative to the trained baseline, without increasing model size. The deeper configuration achieved lower validation loss during the first five epochs and required less total training time than the ten-epoch configuration.

### Training curves

![Training and validation loss](loss_curves.png)

![Validation perplexity](perplexity_curve.png)

### Experimental comparison

![Experimental comparison](experimental_comparison.png)

![Comparative validation learning curves](experimental_learning_curves.png)

## Performance improvement mechanisms

- **Multi-head attention:** learns multiple contextual relationships between characters.
- **Causal masking:** prevents future-token information leakage during next-token prediction.
- **Positional embeddings:** encode character order within the context window.
- **Residual connections and layer normalisation:** support gradient propagation and training stability.
- **Dropout:** provides regularisation to mitigate overfitting.
- **AdamW and gradient clipping:** support adaptive optimisation and control excessive gradient norms.
- **Model depth and training duration:** both were varied experimentally and improved final validation performance relative to the baseline in the recorded runs.

The individual effects of the architectural and optimisation mechanisms were not isolated experimentally.

## Story generation and checkpoint reuse

The notebook defines `generate_story`, which generates characters autoregressively using temperature scaling and top-k sampling. After running the model class definitions and vocabulary setup, the saved best checkpoint can be loaded using:

```python
checkpoint = torch.load(
    "best_tiny_transformer.pt", map_location=device, weights_only=True
)
loaded_model = TinyTransformer(**checkpoint["config"]).to(device)
loaded_model.load_state_dict(checkpoint["model_state_dict"])
loaded_model.eval()

print(generate_story(
    loaded_model,
    prompt="Once upon a time",
    max_new_tokens=600,
    temperature=0.8,
    top_k=20
))
```

Use the checkpoint's original `stoi` and `itos` mappings with the notebook's encoding and decoding functions. The checkpoint stores model weights, architecture configuration, vocabulary and evaluation metadata. The recorded reload test confirmed matching predictions within numerical tolerance.

## Project files

| File | Description |
|---|---|
| `Lab03_TinyTransformer.ipynb` | Main implementation and executed results |
| `baseline_model.pt` | Baseline model weights |
| `deep_model.pt` | Four-layer model weights |
| `long_model.pt` | Ten-epoch model weights |
| `best_tiny_transformer.pt` | Complete best-model checkpoint |
| `baseline_training_results.csv` | Baseline metrics by epoch |
| `experiment_results.csv` | Comparative experimental metrics |
| `loss_curves.png` | Training and validation loss curves |
| `perplexity_curve.png` | Baseline validation perplexity |
| `experimental_comparison.png` | Comparison of performance and computational cost |
| `experimental_learning_curves.png` | Validation loss across configurations |
| `generated_stories.txt` | Original generated story samples |
| `comparative_stories.txt` | Story samples from all three configurations |

## Limitations and future work

Generated samples contain spelling errors, grammatical inconsistencies, repetition and limited narrative coherence. Lower character-level perplexity does not necessarily imply better story quality. The small training subset, character-level tokenisation and short context window may constrain performance. The comparisons use single training runs and sampled validation batches, so statistical significance has not been established.

Future work could investigate subword tokenisation, longer context windows, larger training subsets, learning-rate scheduling and repeated experiments with multiple random seeds.

## Conclusion

The project demonstrates the implementation, training, evaluation and saving of a small Transformer language model. Among the tested configurations, the two-layer model trained for ten epochs achieved the best recorded validation performance while retaining the baseline parameter count.

## Resources

- [TinyStories dataset](https://huggingface.co/datasets/roneneldan/TinyStories)
- [PyTorch documentation](https://docs.pytorch.org/)
- [Hugging Face Datasets documentation](https://huggingface.co/docs/datasets/)
