# Local integration qualification

The 2026-12-24 qualification uses clean archives of main
`8a1af3d7fa7b7817c4acba2b16f124fa5b4f3e89` on Linux x86_64.
The Python and packaging checks mirror the ordinary test workflow using local
tools. The Studio build and browser checks use a separate clean archive.
[Consolidated acceptance #213](https://github.com/egohygiene/mindgarden/issues/213)

## Results

| Check | Result |
| --- | --- |
| Standalone tests on Python 3.12.14 and 3.13.5 | Both runs completed 895 cases with 893 passes and two tests skipped for absent distribution artifacts. Python 3.12.14 took 2572.797s and 3.13.5 took 2423.094s. The two distribution cases passed separately against each version's built artifacts. Compile checks passed on both versions. |
| Source and wheel distributions | Both builds succeeded on both Python versions. The artifact assertions verified the packaged code, fixtures, and dependency-free metadata. |
| Installed wheel | Both fresh installs passed the CLI commands, dependency-free library validation, and network-disabled registry replay. |
| Studio | TypeScript and Vite built. All 12 web tests passed. |
| Chromium | Navigation and axe passed at 1440, 390, and 320 pixels. The scope replay verified revoked excerpts and expired outputs. The fictional assistant replay verified exact citations, cancellation, context fallback, tab-only history, and both booklet editions at desktop and mobile widths. |
| Selected local workflow | Consultation, Drive-shaped refresh through a fixture provider, and scoped research matched their golden receipts. |

The installed registry rehearsal registers two fictional gardens, reads scoped
reviewed evidence, builds a local public projection, and restores a registry
snapshot. It verifies that refreshed authority reproduces the same search
results and that the canonical files stay byte-identical. It disables
networking in the process. The browser replays use fictional gardens and a
fixture provider over loopback. The native macOS runner, hosted CI, and
external consumer acceptance are separate checklist items.

## Reproduce the checks

Create separate clean archives for the suite, distribution build, and Studio.
Use the declared test tools from `requirements/test.txt` and build backend
from `pyproject.toml`. Both Python 3.12.14 and 3.13.5 used build 1.3.0,
setuptools 80.9.0, and jsonschema 4.25.1. The package smoke tests use an
isolated runtime with PYTHONPATH unset.

```sh
python -B -m compileall -q src scripts tests
python -B -m unittest discover --start-directory tests --verbose
```

From a separate clean archive, build and install the runtime package with
the same Python version.

```sh
python -B -m build --sdist --wheel --no-isolation --outdir ../dist
mkdir -p .cache/dist
cp ../dist/mindgarden-0.1.0.tar.gz ../dist/mindgarden-0.1.0-py3-none-any.whl .cache/dist/
python -B -m unittest tests.test_distribution --verbose
uv venv --offline --python "$(command -v python)" ../installed
uv pip install --offline --no-index --no-deps --python ../installed/bin/python \
  ../dist/mindgarden-0.1.0-py3-none-any.whl
cli="../installed/bin/mindgarden"
fixture="$PWD/tests/fixtures/public-garden"
env -u PYTHONPATH "$cli" --version
env -u PYTHONPATH "$cli" version
env -u PYTHONPATH "$cli" init --help
env -u PYTHONPATH "$cli" migrate --help
env -u PYTHONPATH "$cli" validate --repository-root "$fixture"
env -u PYTHONPATH "$cli" verify --repository-root "$fixture"
env -u PYTHONPATH "$cli" publish verify --repository-root "$fixture"
env -u PYTHONPATH ../installed/bin/python -I -c 'from pathlib import Path; import mindgarden; assert "site-packages" in mindgarden.__file__; assert mindgarden.__version__ == "0.1.0"; assert mindgarden.validate_repository(Path("tests/fixtures/public-garden")) == 3'
env -u PYTHONPATH ../installed/bin/python -I scripts/registry_demo.py \
  --workspace "$registry_workspace" --require-installed
node --version | rg '^v24\.'
```

Set `registry_workspace` to a fresh private directory outside the checkout.
The Studio checks used Node 24.19.0, npm 11.9.0, Vite 8.3.8, and the local npm
cache. Set `axe_bundle` to the locally installed axe-core 4.10.3 script.
The browser replays used Playwright 1.62.0 and Chromium 151.0.7922.173.

```sh
npm --prefix web ci --offline --no-fund --audit=false
npm --prefix web run build
npm --prefix web test
python3.12 -B scripts/check_studio_browser.py \
  --chromium /usr/bin/chromium --axe "$axe_bundle" --webgl
python3.12 -B scripts/check_studio_scope_browser.py --chromium /usr/bin/chromium
python3.12 -B scripts/check_studio_assistant_browser.py \
  --chromium /usr/bin/chromium --axe "$axe_bundle"
```

The selected workflow's consultation, Drive-shaped capture and refresh, and
scoped research receipts also matched their expected synthetic results. The
replays blocked network calls in the process and used workspace paths
separate from the code checkout.

```sh
for proof in consultation drive_consultation research; do
  python3.12 -S "scripts/${proof}_demo.py" \
    --workspace "$proof_root/${proof}-demo" --check-golden --require-source
done
```

## Combined draft checkout

The evaluator #228, digest #229, onboarding #230 and return plan #232 each
target the same main revision. The scratch checkout below has tree
`fca8c44c9b872cfa12399da6eb82a1a5613c06fb`. It passed all 17 new focused
tests on each Python version. [Draft index](open-issue-coverage.md)

```sh
git fetch origin refs/pull/228/head refs/pull/229/head refs/pull/230/head refs/pull/232/head
git worktree add --detach "$combined_checkout" 8a1af3d7fa7b7817c4acba2b16f124fa5b4f3e89
cd "$combined_checkout"
git cherry-pick \
  275dd8eade8db464fc55c6226eb011a0fcb04cac \
  e6c56d660f10a16293602f1edd21830226c3828e \
  625d855748bdd69c6a1aa1e38ce9ff24dccf7c2d \
  8a955a78a1d768d6cae05f8ef1cf716462aebba8 \
  debe78a63871512dda2c42a7486486c708965fbc
git rev-parse 'HEAD^{tree}'
PYTHONPATH=src python -B -m unittest -q \
  experiments.workflow_conformance.test_run experiments.activity_digest.test_model \
  experiments.resume_checkpoint.test_run tests.test_agent_onboarding
```
