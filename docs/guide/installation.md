# Installation

Conda and a local checkout of the repository are required for the installation. To create the development environment and install the package in editable mode, run the following commands from the root of the checkout:

```sh
conda env create -f environment.yml
conda activate obelos
python -m pip install -e .
```

To display the version of the package and the platform after the installation, run the diagnostics command:

```sh
obelos info
```
