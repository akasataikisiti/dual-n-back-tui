# Arch Linux

This recipe builds the Python source archive from GitHub Releases. It has not been submitted to the AUR. No GitHub, AUR or PyPI login is needed to build it.

## Build locally

Install the Arch base-devel toolchain and Python. Review the PKGBUILD, then run these commands from this directory as a regular user.

```sh
makepkg --verifysource
makepkg
```

To install the resulting Arch package, run `sudo pacman -U ./dual-n-back-tui-1.1.0-1-any.pkg.tar.zst`. Check `type -a dnb` if you also installed the uv version. The Arch launcher is `/usr/bin/dnb`.

## Maintainer notes

For a new version, update pkgver and the SHA-256 digest using the published source archive and SHA256SUMS. Reset pkgrel to 1. Rebuild, then regenerate metadata with `makepkg --printsrcinfo > .SRCINFO`.

Before submitting, review the [AUR submission guidelines](https://wiki.archlinux.org/title/AUR_submission_guidelines), recheck the name on the AUR and in official repositories, and configure the maintainer account and SSH key. Use a separate AUR checkout on the master branch. Copy only PKGBUILD and .SRCINFO into that checkout. Review the staged files before committing and pushing. Keep generated archives and the upstream Git history out of the AUR repository.
