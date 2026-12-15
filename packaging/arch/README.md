# Building SomaWave for Arch Linux

Build distribution packages in a fresh Arch devtools chroot
with `base-devel`. Build as an unprivileged user. The PKGBUILD declares the
runtime and Python build dependencies. Install missing dependencies through
Pacman in the build environment. Run the following from this directory once
the dependencies, `namcap`, and `desktop-file-utils` are available:

```bash
makepkg --verifysource
extra-x86_64-build
package=$(makepkg --packagelist)
namcap PKGBUILD "$package"
desktop-file-validate somawave.desktop somawave-terminal.desktop
pacman -Qip "$package"
pacman -Qlp "$package"
```

Use a public packager identity in the makepkg configuration and a build path
without personal information. Preserve `.BUILDINFO`, `.PKGINFO` and `.MTREE`.
Check build paths, packager identity and the clean dependency inventory before
distribution. In a disposable Arch environment, verify installation, playback,
desktop launch, upgrade, removal, and reinstallation. Use an isolated XDG
profile to verify that settings, favorites, history, and the cache survive.

Keep `somawave.install` beside the PKGBUILD. The package supplies
`somawave.svg.tpl` under both `/usr/share/omarchy/icons/arcade` and
`/usr/share/omarchy/icons/papercraft`. Test an upgrade from the previous stable package.
For upgrades from 1.0.3-1, confirm the old hook and its private SVG link disappear. Check that
`omarchy-theme-set-icons` updates the active session after each transaction.

When checking launcher artwork, use one installation at a time. A previous
system-wide scalable SVG may take priority over the standalone full-color
PNG in some launchers. Finish migration before checking the fallback.

For each release, update `pkgver`, reset `pkgrel` to 1, and verify the versioned
GitHub source distribution against that release's manifest before recording its
SHA-256 in the PKGBUILD. Verify packaging file checksums after any launcher
changes. Increase `pkgrel` for packaging-only revisions.

Copy the validated package to the permanent release directory. From that
directory:

```bash
package=somawave-1.0.4-1-any.pkg.tar.zst  # Match the version just built.
sha256sum "$package" > SHA256SUMS-arch
sha256sum -c SHA256SUMS-arch
```
