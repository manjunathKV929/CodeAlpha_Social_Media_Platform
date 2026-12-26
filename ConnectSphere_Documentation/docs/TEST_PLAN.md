# Test Plan

## Test strategy
Use Django's test framework and API test tools where applicable. Include model, view/API, permission and integration tests. Manual browser checks supplement automated tests.

## Authentication
- Valid registration succeeds.
- Duplicate username/email policy is enforced.
- Invalid fields and weak passwords are rejected.
- Valid login succeeds; invalid login fails.
- Logout invalidates the session.
- Anonymous users cannot perform protected actions.

## Profiles
- Profile is created for each registered user.
- User can update own profile.
- User cannot update another profile.
- Public profile does not expose email or private fields.
- Invalid avatar and oversized file are rejected.

## Posts
- Authenticated user can create a post.
- Blank/oversized content is rejected.
- Author can edit/delete own post.
- Other users cannot edit/delete it.
- Invalid or oversized image upload is rejected.
- Feed includes own and followed users' posts, not unrelated users' posts.

## Comments
- Authenticated user can comment.
- Blank/oversized comment is rejected.
- Author can delete own comment.
- Other users cannot delete it.

## Likes
- Like is persisted.
- Repeated like does not duplicate.
- Unlike removes the current user's like.
- Counts match persisted rows.

## Follows
- Follow/unfollow works.
- Duplicate follow is prevented.
- Self-follow is rejected.
- Follower/following lists are correct.

## Security and integration
- CSRF is enforced for unsafe session-authenticated requests.
- Unauthenticated requests are rejected.
- Object ownership is checked server-side.
- Invalid IDs return safe errors.
- No secrets appear in responses or logs.
- Critical flows work at mobile and desktop widths.

## Completion rule
Record actual test commands and results. Never mark an unexecuted test as passed.
