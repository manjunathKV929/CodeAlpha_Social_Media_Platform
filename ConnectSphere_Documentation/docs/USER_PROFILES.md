# User Profiles

## Profile fields
- Username (from Django User; unique).
- Display name.
- Profile photo/avatar.
- Bio.
- Optional website.
- Optional location.
- Joined date.
- Post count, follower count and following count.

## User stories
- A user can view their profile.
- A user can edit only their own profile.
- A user can view another user's public profile.
- A user can open followers and following lists.
- A user can navigate from a post author to that profile.

## Validation
- Apply maximum lengths to display name and bio.
- Validate website URLs.
- Validate avatar content type and actual image decoding, not just filename extension.
- Apply an upload size limit.
- Use a safe default avatar when no image exists.

## Privacy
Public profile responses must not include email, password data, session information or other private account fields. In the first release, public profile pages and `/api/users/` endpoints require an authenticated session (`IsAuthenticated`), and expose only public profile fields.
