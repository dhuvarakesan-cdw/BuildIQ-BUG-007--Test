# Patient scheduling frontend

From `frontend/`, run `npm ci` to install dependencies and `npm run dev` to
start Vite locally.

Set `VITE_CLINIC_PHONE` to the approved public clinic scheduling number before
running `npm run build` for production. Set it in the build environment or in
`frontend/.env.production.local`. Vite embeds this value in the browser bundle,
so do not use a private number or any other secret. Rebuild when the number
changes.

Use 7–15 digits with an optional leading `+`. Spaces, parentheses, periods, and
hyphens are allowed for display and are removed from the `tel:` link. Do not
include an extension. If the number is missing or invalid, the help card asks
patients to use the number on their clinic paperwork instead; it never uses a
sample number.
