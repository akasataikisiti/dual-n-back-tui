# Release checklist

1. Update `dual_n_back_tui/__init__.py` and the example wheel URLs in both READMEs. Commit to main and check Tests.
2. Run the Release workflow on main with the PyPI checkbox off to test packaging without publishing.
3. Push a matching version tag, for example `git tag v1.0.0 && git push origin v1.0.0`. The workflow checks the version, builds and tests the wheel and standalone apps, and publishes a GitHub release with SHA256SUMS.
4. For PyPI, register a [pending trusted publisher](https://pypi.org/manage/account/publishing/) once. Use project `dual-n-back-tui`, owner `akasataikisiti`, repository `dual-n-back-tui`, workflow `release.yml`, environment `pypi`. After registration set the GitHub Actions repository variable `PYPI_ENABLED` to `true` for future tags. No API token is needed.
5. To publish a previously released tag for the first time, run Release manually on that tag with `publish_pypi` checked. This uploads the original GitHub distributions after checksum verification. PyPI versions cannot be overwritten.
