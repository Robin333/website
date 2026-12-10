"""Stand-in for the private model-access layer used to run this study.

The models were called through cloud APIs; the access layer itself isn't published. To re-run a game, implement
Models.call() with your own provider's client, returning the same fields. village.py registers the seven models
used (EXTRA), by the providers' identifiers on the run dates.
"""

MODELS = {}
EXTRA_MODELS = {}


class Models:
    def call(self, key: str, prompt: str, max_tokens: int = 700) -> dict:
        """Return {"text", "model_id", "vendor", "input_tokens", "output_tokens", "stop_reason", "seconds", "ok"}."""
        raise NotImplementedError("Plug in your own API client here (see the module docstring).")
