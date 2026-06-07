# ComfyNode

ComfyUI custom node for iterating through a JSON list of prompts and filepaths.

## Node

`JSON Prompt/Filepath Iterator`

Inputs:

- `json_path`: path to a JSON file containing a list of objects.
- `prompt_key`: key to read the prompt from, default `prompt`.
- `filepath_key`: key to read the filepath from, default `filepath`.
- `wrap`: when enabled, start again at index `0` after the final entry.
- `reset`: when enabled, reset this node back to index `0`.

Outputs:

- `prompt`
- `filepath`
- `index`
- `count`

Example JSON:

```json
[
  {
    "prompt": "a cinematic portrait in soft window light",
    "filepath": "/path/to/output/image_001.png"
  },
  {
    "prompt": "a misty forest at sunrise",
    "filepath": "/path/to/output/image_002.png"
  }
]
```

The iterator stores its current position in `.json_auto_iterator_state.json`.
