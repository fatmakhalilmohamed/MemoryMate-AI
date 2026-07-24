# MemoryMate LoRA Training

The application uses `google/flan-t5-base`. This folder fine-tunes the same
model with a small bilingual memory-support dataset and saves a LoRA adapter.

## Kaggle

1. Create a Kaggle notebook and enable a GPU accelerator.
2. Upload the project folder as a Kaggle dataset, or upload this `training`
   folder.
3. Run `kaggle_training.ipynb`.
4. Download the generated `memorymate-finetuned.zip`.
5. Extract it into `models/memorymate-finetuned` in the application.
6. Set `USE_FINE_TUNED_MODEL=true` in `config.env`.
7. Run `python scripts/test_model_loader.py`.

The app automatically loads the adapter when `adapter_config.json` exists.
