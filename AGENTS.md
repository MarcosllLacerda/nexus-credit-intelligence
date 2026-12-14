# Nexus development instructions

- Work in the existing checkout. Cloud tasks are already isolated.
- Use Python 3.12 and Node.js 24. Install with the root requirements and constraints files and the frontend npm lockfile.
- Run the deterministic demo profile for fast integration. Use the local UCI ZIP for real profiles and use separate runtime directories for independent runs.
- Preserve the MIT license. Keep raw inputs, row-level Parquet, split IDs, model binaries and experiment stores out of Git.
- Keep train, validation, calibration and test isolated. Freeze the pipeline and cutoff before final evaluation. Exclude ID and demographics from educational scoring. Keep positive payment-code delays and the April-to-September mapping.
- Test Python with pytest and dbt. Run the TypeScript build and browser suite when changing UI or API behavior. Record only executed outcomes.
- Avoid automatic merges or public deployments. Use a distinct branch for pull requests.
