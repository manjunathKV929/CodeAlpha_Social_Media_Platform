# Frontend Guidelines

## Stack
Use HTML5, CSS3 and vanilla JavaScript. Do not introduce a frontend framework unless requirements are explicitly revised.

## Structure
Organize templates, static CSS and JavaScript by feature. Keep shared API and CSRF helpers in reusable files.

## JavaScript
- Use `fetch` with explicit methods and headers.
- Include CSRF tokens on unsafe methods when using Django session authentication.
- Handle non-2xx responses and network errors.
- Disable duplicate submissions while requests are pending.
- Render user-generated content using `textContent` or safe templates; do not inject untrusted strings with `innerHTML`.
- Do not store passwords or session identifiers in localStorage.
- Keep server data authoritative.

## Forms
Provide client-side usability validation, but repeat all validation on the server. Show field-specific errors and preserve safe user input when appropriate.

## Images
Show previews before upload where useful. Do not treat a client-side file check as a security control.

## Quality
Use semantic HTML, modular CSS, consistent naming and responsive layouts. Avoid large monolithic JavaScript files and inline event handlers.
