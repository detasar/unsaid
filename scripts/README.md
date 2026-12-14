# Build the downloads

[Contributing](../CONTRIBUTING.md) · [Published packages](../dist/v0.2.0/) · [Frozen manuals](manual/README.md)

From the repository root, use a temporary destination. This keeps the reviewed archives intact.

```sh
tmp=$(mktemp -d)
out=$(cd "$tmp" && pwd -P)
python3 -B scripts/build_dist.py "$out"
diff -u dist/v0.2.0/SHA256SUMS.txt "$out/SHA256SUMS.txt"
(cd "$out" && shasum -a 256 -c SHA256SUMS.txt)
```

[build_dist.py](build_dist.py) has a fixed file list, timestamps, permissions, ordering and storage method. It refuses symbolic links in required sources and output paths. The skill and project rules ship separately and inside the plugin. Each manual in the plugin comes from [manual/](manual/README.md).

Without an argument the builder writes to `dist/v0.2.0/`. Keep the historical archives in the parent directory unchanged.
