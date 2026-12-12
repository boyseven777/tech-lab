# images/ (git-ignored)

Do **not** commit binary NOS images (`.tar.xz`, `.qcow2`, `.tgz`, `.iso`, etc.) into git.
Canonical copies live on the home NAS share (`//10.10.10.101/media/studies/lab-images/` — `M:\studies\lab-images\` on Windows, `/mnt/media/studies/lab-images/` on Fedora, `/Volumes/media/studies/lab-images/` on macOS), with a backup mirror on the Deco USB share (`//10.10.10.254/G/Studies/lab-images/` — `K:\Studies\lab-images\` / `/mnt/deco/Studies/lab-images/` / `/Volumes/10.10.10.254/Studies/lab-images/`).

See [../docs/images.md](../docs/images.md) for the verified SHA-256 inventory and Containerlab import commands.
