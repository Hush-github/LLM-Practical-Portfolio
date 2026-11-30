# Fine-Tuning an LLM Using LoRA

**Module:** PUSL 3205 – Large Language Models and Generative AI  
**Practical:** Lab Sheet 4  
**Domain:** E-commerce Customer Support

## Project overview

This project fine-tunes Qwen2.5-0.5B-Instruct using Low-Rank Adaptation (LoRA) and supervised fine-tuning with Hugging Face TRL. The objective is to adapt a small instruction-tuned language model to customer support requests and compare its responses before and after training using identical evaluation questions.

## Dataset

The public [Bitext Customer Support LLM Chatbot Training Dataset](https://huggingface.co/datasets/bitext/Bitext-customer-support-llm-chatbot-training-dataset) contains 26,872 records. After filtering five intents, removing missing or empty entries and deduplicating normalised questions, 3,978 records remained. A balanced subset was sampled using random seed 42.

| Intent | Training | Held-out testing |
|---|---:|---:|
| Cancel order | 20 | 2 |
| Track order | 20 | 2 |
| Change order | 20 | 2 |
| Place order | 20 | 2 |
| Get refund | 20 | 2 |
| **Total** | **100** | **10** |

The evaluation uses five additional questions selected from the training set, giving 15 evaluation questions in total. There is no exact normalised question overlap between the training and held-out sets. Examples are formatted as conversational prompt-completion pairs.

## Environment

| Component | Recorded configuration |
|---|---|
| Platform | Google Colab |
| GPU | NVIDIA A100-SXM4-80GB |
| GPU memory | 79.25 GiB |
| PyTorch | 2.14.1+cu130 |
| CUDA | 13.0 |
| Base model | Qwen/Qwen2.5-0.5B-Instruct |
| Base model parameters | 494,032,768 |

## Installation and execution

1. Open [Google Colab](https://colab.research.google.com/) and upload `Lab04_LLM_Fine_Tuning.ipynb`.
2. Select **Runtime → Change runtime type → GPU**.
3. Run the installation cell, then restart the runtime if required.
4. Execute the remaining cells in order, starting with the imports. The notebook downloads the public model and dataset automatically.
5. Review the training logs, generated responses and evaluation graphs. Download the generated files before disconnecting the runtime.

The notebook uses the following dependencies:

```bash
pip install transformers==4.56.2 datasets==4.1.1 peft==0.17.1 trl==0.23.1 accelerate==1.10.1 bitsandbytes==0.47.0 rouge-score
```

PyTorch, pandas, NumPy and Matplotlib are also required and were available in the Colab environment.

**Compatibility note:** The recorded run encountered a bitsandbytes CUDA 13.0 binary loading error. Standard LoRA training nevertheless completed using `adamw_torch`, without quantisation. For future runs, use a bitsandbytes release compatible with the runtime if quantisation is needed. The public model and dataset do not require a Hugging Face token under normal access conditions.

## Methodology

1. Identify GPU resources and load the pre-trained model and tokenizer.
2. Download, clean, sample and format the dataset.
3. Generate baseline responses to five seen and ten unseen questions.
4. Configure LoRA through PEFT and train using TRL SFTTrainer.
5. Generate fine-tuned responses using the same questions, system prompt and deterministic decoding settings.
6. Compare responses qualitatively and calculate ROUGE-L F1 scores against reference answers.
7. Save the adapter, datasets, logs, graphs and evaluation results.

## Training configuration

| Parameter | Value |
|---|---|
| LoRA rank | 16 |
| LoRA alpha | 32 |
| LoRA dropout | 0.05 |
| Target modules | `q_proj`, `k_proj`, `v_proj`, `o_proj` |
| Epochs | 3 |
| Batch size | 2 |
| Gradient accumulation | 4 |
| Effective batch size | 8 |
| Learning rate | 0.0002 |
| Maximum sequence length | 512 |
| Optimiser | AdamW (PyTorch) |
| Warm-up ratio | 0.05 |
| Completion-only loss | Enabled |
| Gradient checkpointing | Enabled |
| Random seed | 42 |

Standard LoRA was selected because the small base model fits comfortably on the available GPU; four-bit QLoRA was not necessary.

## Results

### Training performance

| Metric | Recorded result |
|---|---:|
| Total adapted model parameters | 496,195,456 |
| Trainable parameters | 2,162,688 |
| Trainable parameter percentage | 0.4359% |
| Optimisation steps | 39 |
| Training runtime | 41.19 seconds |
| First-step loss | 1.6599 |
| Final-step loss | 1.0007 |
| Lowest recorded step loss | 0.9134 |

The first-to-last step loss decreased by approximately 39.7%. This indicates adaptation to the training data but does not independently demonstrate generalisation.

### Model comparison

| Question type | Original ROUGE-L | Fine-tuned ROUGE-L | Absolute change (approx.) |
|---|---:|---:|---:|
| Seen (5) | 0.1952 | 0.3066 | +0.1115 |
| Unseen (10) | 0.1906 | 0.2892 | +0.0986 |
| Overall (15) | 0.1921 | 0.2950 | +0.1029 |

The overall relative improvement was approximately **53.6%**, calculated from the reported rounded scores. ROUGE-L improved on 13 of the 15 questions. Fine-tuned responses generally became more aligned with the customer support domain, although improvements were not uniform.

## Project files

| File | Description |
|---|---|
| `Lab04_LLM_Fine_Tuning.ipynb` | Main notebook containing implementation and recorded outputs |
| `Lab04_LLM_Fine_Tuning.ipynb - Colab.pdf` | PDF export of the experiment |
| `README.md` | Project documentation |

The notebook also generates the following artefacts when executed successfully. Add them to the repository if required; they are not assumed to be included in the uploaded files.

- `training_dataset.csv` and `testing_dataset.csv`
- `formatted_training_dataset.jsonl`
- `original_model_results.csv` and `model_comparison_results.csv`
- `evaluation_summary.csv` and `training_logs.csv`
- `training_loss.png` and `model_performance_comparison.png`
- `customer_support_lora_adapter/` — trained adapter and tokenizer files

## Limitations

- Only 100 training examples and 15 evaluation questions were used.
- Synthetic linguistic variations may introduce semantic similarities between training and held-out questions.
- ROUGE-L measures textual overlap rather than factual accuracy or customer satisfaction.
- No separate validation set or hyperparameter comparison was used.
- Some generated responses contain unresolved template placeholders such as `{{Website URL}}`.
- The model is not connected to real customer accounts or transaction systems and cannot actually process orders or refunds.
- Runtime and dependency compatibility may vary across hardware and software environments.

## Conclusion

The experiment demonstrates that LoRA can improve domain-specific response alignment while training only a small fraction of model parameters. Improvements on held-out questions provide preliminary evidence of generalisation within the selected dataset. Larger and more diverse evaluation samples, human assessment and validation experiments would be needed to establish practical reliability.

## References and resources

- [Bitext customer support dataset](https://huggingface.co/datasets/bitext/Bitext-customer-support-llm-chatbot-training-dataset)
- [Qwen2.5-0.5B-Instruct model card](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct)
- Hu et al. (2022). [LoRA: Low-Rank Adaptation of Large Language Models](https://arxiv.org/abs/2106.09685).
- Lin, C.-Y. (2004). [ROUGE: A Package for Automatic Evaluation of Summaries](https://aclanthology.org/W04-1013/).
- [Hugging Face PEFT documentation](https://huggingface.co/docs/peft/)
- [Hugging Face TRL SFTTrainer documentation](https://huggingface.co/docs/trl/en/sft_trainer)
- [Hugging Face Datasets documentation](https://huggingface.co/docs/datasets/)

## Licence and academic use

Consult the original model and dataset cards for their respective licence terms before redistributing model weights or dataset samples. This repository documents an educational experiment; it is not a production customer support system. No additional repository licence is asserted here.
