# Installation

The installation requires Conda and a local checkout of the repository. From the root of the checkout, the commands below create the development environment and install the package in editable mode:

```sh
conda env create -f environment.yml
conda activate obelos
python -m pip install -e .
```

The diagnostics command then displays the version of the package and the platform:

```sh
obelos info
```
