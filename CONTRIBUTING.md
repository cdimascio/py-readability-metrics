# 🚧 Contributing

![Tests](https://github.com/cdimascio/py-readability-metrics/actions/workflows/tests.yml/badge.svg) ![Python](https://img.shields.io/badge/python-3.8%2B-blue.svg) [![Documentation Status](https://readthedocs.org/projects/py-readability-metrics/badge/?version=latest)](https://py-readability-metrics.readthedocs.io/en/latest/?badge=latest) [![wheel](https://img.shields.io/badge/wheel-yes-ff00c9.svg)](https://pypi.org/project/py-readability-metrics/) [![](https://img.shields.io/gitter/room/cdimascio-oss/community?color=%23eb205a)](https://gitter.im/cdimascio-oss/community)
 [![MIT license](https://img.shields.io/badge/License-MIT-green.svg)](https://lbesson.mit-license.org/)
 
## How To

Need help? Reach out on [gitter](https://gitter.im/cdimascio-oss/community)

### Prerequisites

Use Python 3.8 or newer and install the dependencies.
```
pip install .
python -m nltk.downloader punkt_tab
```

### Code

1. Fork the repo
2. Make a change
3. Create and/or update tests
4. Run tests and ensure they pass

```shell
python -m unittest discover -v
```

5. Submit a PR

### Tips: Implmementing a new scorer

All scorers follow a very similar implementation pattern: 
_The following use [ARI](https://github.com/cdimascio/py-readability-metrics/blob/master/readability/scorers/ari.py) as an example_
- each scorer lives in the [scorers](https://github.com/cdimascio/py-readability-metrics/blob/master/readability/scorers) directory  
- each scorer has a [constructor](https://github.com/cdimascio/py-readability-metrics/blob/master/readability/scorers/ari.py#L17) that takes `statistics` and is registered [here](https://github.com/cdimascio/py-readability-metrics/blob/master/readability/readability.py#L11). 
- each scorer implements a method `score` and returns a `Result`. See [ARI](https://github.com/cdimascio/py-readability-metrics/blob/master/readability/scorers/ari.py#L16) for an example
- each scorer provides a test(s) in [test/test_readability](https://github.com/cdimascio/py-readability-metrics/blob/master/test/test_readability.py#L13)

### Docs

Prequisites:
1. Install Sphinx

```shell
pip install -U sphinx m2r
```

Modify Documentation

1. Fork the repo
2. Navigate to `docs`
3. Make a change
4. Rebuild docs

   ```shell
   make html
   open build/html/index.html # open index.html for review in browser
   ```

## Publish docs

Contributors should ignore the steps below.

1. Login to https://readthedocs.org/
2. Run build

## Publish to PyPI

Update the version in `setup.py`, `readability/__init__.py` and
`docs/source/conf.py`. Commit the release and run the checks from the repository root.
Replace 1.6.0 with the version being released.

```shell
./publish.sh 1.6.0
```

The script uses `.venv-release`, builds from the committed tree in a temporary
directory and runs the tests against the installed wheel. After the commit
lands on master and CI passes, run the following from that commit.

```shell
./publish.sh 1.6.0 --upload
```

Enter a project-scoped PyPI token when Twine prompts for a password.
The script leaves tags and GitHub releases to the maintainer.
