# Contributing

1. Keep all examples synthetic. Never add employer/client code, names, screenshots, URLs, credentials, identifiers or data.
2. Add focused tests for every new safety property and adversarial scenario.
3. Document whether each control is implemented, proposed or experimentally evaluated.
4. Run the full suite before submitting changes:

   ```bash
   python -m pytest -v
   ```

   The suite can also be run without pytest using:

   ```bash
   python -m unittest discover -s tests -v
   ```

5. Update `docs/TEST_INVENTORY.md` and `docs/CONTROL_MAPPING.md` whenever tests or control behaviour change.
6. Do not describe this demonstrator as production-ready, a security certification or a model benchmark unless separate evidence supports that claim.
7. Do not commit `.env` files, local recovery artifacts, caches, credentials or generated runtime data.
