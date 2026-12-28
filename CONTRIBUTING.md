# Contributing

Hey y'all! Thank you for your interest in contributing to this project!

This repository is an open space to explore, reproduce, test, break, and improve a deep-learning-based rooftop segmentation and solar potential estimation pipeline.

Contributions are welcome from students (I'd especially love to see my juniors at NITJ engaging with this opportunity!), researchers, developers, and anyone interested in geospatial analysis, computer vision, signal processing, solar energy, or open-source software.

You do not need to be an expert to contribute. Documentation improvements, bug reports, tests, reproducibility checks, and well-explained questions are valuable contributions too.

You're also encouraged to build independent extensions, experiment with new architectures and datasets, or develop entirely new approaches. XXCI-300 minor-project proposals are welcome! NITJ juniors interested in pursuing these ideas as independent research and potentially publishing a paper can email me at **chinmay.deo@telwise-research.com** using their institutional email. I'd be happy to provide research mentorship and partial financial support towards eligible conference and publication expenses subject to discussion and available resources (formal language for 'according to how broke I currently am").

## 1. Understand the repository workflow

This project uses two shared branches:

- `main`: the stable branch containing the public-facing project. (DON'T TOUCH THIS BRANCH!)
- `community/dev`: the integration branch for community contributions.

**Do not push directly to either shared branch.**

All contributions must come through pull requests. Contributors work on their own forks, and approved changes are integrated into `community/dev` after review.

Periodically, sufficiently tested and reviewed changes from `community/dev` may be merged into `main` (by me or any other maintainers who might be appointed in the future).

## 2. Before you start

- Read the [README](README.md) to understand the project and its current capabilities.
- Check existing [issues](../../issues) before starting work (If I have allocated them, that is).
- For substantial features, algorithmic changes, or research experiments, open an issue first to discuss the idea.
- If you are unsure where to begin, ask questions through GitHub Issues.

This repository is also intended to be a place to learn collaborative development. Beginners are welcome.

## 3. Fork and clone the repository

Click **Fork** on GitHub to create your own copy of this repository.

Clone your fork (local setup):

```bash
git clone https://github.com/<your-username>/DL_Based_Solar_Potential_Estimation.git
cd DL_Based_Solar_Potential_Estimation
```

Add the original repository as an upstream remote:

```bash
git remote add upstream https://github.com/Chinmay-Deo-2004/DL_Based_Solar_Potential_Estimation.git
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

On Windows:

```bash
.venv\Scripts\activate
```

On Linux/macOS:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
streamlit run app/streamlit_app.py
```

Some workflows, particularly model training, may require additional datasets or model files. Consult the README and relevant notebook instructions before running them.

## 4. Sync with the integration branch and create your working branch

Before starting work, make sure your local repository is up to date with the upstream integration branch.

Fetch the latest changes:

```bash
git fetch upstream
```

If this is your first contribution, create a local tracking branch for `community/dev`:

```bash
git switch -c community/dev --track upstream/community/dev
```

For subsequent contributions, switch to your existing local integration branch and update it:

```bash
git switch community/dev
git pull --ff-only upstream community/dev
```

Now create your own working branch:

```bash
git switch -c <type>/<short-description>
```

Examples:

```bash
git switch -c fix/raster-crs-handling
git switch -c feat/rooftop-export
git switch -c docs/setup-instructions
git switch -c test/solar-energy-estimation
```

Keep each branch focused on one contribution. Do not make changes directly on `main` or `community/dev`.

## 5. Make your contribution

Some areas where contributions may be useful:

- **Bug fixes:** identify and resolve incorrect or unexpected behaviour.
- **Testing:** add tests for preprocessing, segmentation, geospatial operations, and solar calculations.
- **Documentation:** improve setup instructions, explain assumptions, or document existing functionality.
- **Geospatial processing:** improve raster handling, coordinate reference system management, polygon extraction or area calculations.
- **Computer vision:** investigate segmentation performance, inference strategies and model architectures.
- **Solar modelling:** examine irradiance estimation, system assumptions and energy calculations.
- **Application development:** improve the Streamlit interface, visualisations and data exports.
- **Reproducibility:** verify existing results and document discrepancies.
- Or, like I said, independently building your models, training them, testing them and integrating them with the repo.

Keep changes focused and explainable. If you find something broken, document how to reproduce it.

## 6. Scientific and technical standards

This project involves scientific computation. Changes should be technically justified and reproducible.

When modifying algorithms, models, or calculations:

- Explain the motivation behind the change.
- State relevant assumptions and parameter choices.
- Preserve units and coordinate reference system information.
- Distinguish measured results from estimated values.
- Include comparisons or experiments when claiming an improvement.
- Document relevant datasets, sources, and references.
- Do not commit private, restricted or unlicensed datasets, credentials or model files.

For model-related contributions, include the evaluation methodology and relevant metrics. Where possible, use consistent datasets and evaluation conditions when comparing approaches.

For solar potential estimation, remember that outputs depend on modelling assumptions. Avoid presenting simplified estimates as guaranteed real-world energy production.

## 7. Test your changes

Before submitting a pull request:

- Run the relevant parts of the application or pipeline.
- Test the functionality you have changed.
- Check for unintended changes to existing behaviour.
- Include steps to reproduce the issue or verify the feature.
- Document tests that you could not run and explain why.

Do not claim that a change has been tested if it has not.

## 8. Commit and push your changes

Use clear, descriptive commit messages.

```bash
git add .
git commit -m "Fix raster CRS handling"
```
Unrelated but related note: CRS is nothing but Co-ordinate Reference System, standard terminology used in geospatial software like QGIS. Speaking of which, you can make your own dataset with QGIS as well!

Push your working branch to your fork:

```bash
git push -u origin <your-branch-name>
```

You should push only to your own fork, never directly to the original repository's shared branches.

## 9. Open a pull request

On GitHub, open a pull request from your fork to the original repository.

**Select the following branches explicitly:**

- Base repository: `Chinmay-Deo-2004/DL_Based_Solar_Potential_Estimation`
- Base branch: `community/dev`
- Head repository: `<your-username>/DL_Based_Solar_Potential_Estimation`
- Compare branch: `<your-branch-name>`

**Do not target `main` for community contributions.** All ordinary contribution PRs must target `community/dev` (I can't seem to stress this enough!). 

Your pull request should explain:

1. What problem does this address?
2. What did you change?
3. Why is this change useful?
4. How did you test it?
5. Are there any limitations or follow-up tasks?

Link the relevant issue if one exists.

Keep pull requests focused. Be open to feedback and revisions during review. A pull request is a collaborative discussion, not just a submission.

## 10. Attribution and licensing

By contributing, you agree that your contributions will be made available under the repository's [Apache License 2.0](LICENSE), subject to its terms.

Do not submit material that you do not have permission to distribute. This includes third-party datasets, images, pretrained weights, and code.

Give appropriate attribution to external sources, libraries, datasets, and research.

## 11. Questions and discussions

If you are unsure where to begin, open an issue describing what you would like to explore.

You can start by reproducing an existing result, inspecting a module, writing a test, or documenting something you found confusing.

Curiosity, careful experimentation, and constructive collaboration are encouraged.

Thank you for helping make this project better!
