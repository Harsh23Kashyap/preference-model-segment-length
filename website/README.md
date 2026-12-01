# website

Static site for this study, built with Vite and TypeScript. build/project_data.py projects the saved results into public/data.json; build/check_projection.py checks that projection; tools/check_export.py checks a file exported from the page.

    npm ci
    npm run build      # writes dist/
    npm run check
    npm run preview    # serves on 127.0.0.1

SITE_BASE sets the base path (default "./"). UI-SPEC.md holds the design and UNSLOP_REVIEW.md the interface review.
