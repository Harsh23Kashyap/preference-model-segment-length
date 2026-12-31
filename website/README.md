# Website

Use the gridworld bench to compare two distinct saved cases.

Build the interface from the checked-in public data:

```sh
npm ci
SITE_BASE=/preference-model-segment-length/ npx --no-install vite build
npm run check
```

Omit `SITE_BASE` for a preview at the server root. The full data generator expects the original research inputs described in the repository README.

Check a downloaded packet with `python3 tools/check_export.py <file>`.
